"""SQLite database initialization, migrations, and default seed data."""

from __future__ import annotations

import os
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def resolve_data_dir() -> Path:
    """Resolve writable data directory for desktop/frozen or local dev mode."""
    env_dir = os.environ.get("CONTABILIZAZAP_DATA_DIR", "").strip()
    if env_dir:
        return Path(env_dir).expanduser().resolve()

    if getattr(sys, "frozen", False) or os.environ.get("CONTABILIZAZAP_DESKTOP_MODE") == "1":
        local_app_data = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(local_app_data) / "ContabilizaZap" / "data"

    return Path.cwd() / "data"


def open_database(db_path: str | Path | None = None) -> sqlite3.Connection:
    """Open SQLite connection, ensure tables exist, and seed default templates."""
    if db_path is None:
        db_path = resolve_data_dir() / "balcao.sqlite"

    db_str = str(db_path)
    if db_str != ":memory:":
        os.makedirs(Path(db_str).parent, exist_ok=True)

    conn = sqlite3.connect(db_str, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")

    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS clients (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          name TEXT NOT NULL,
          company TEXT NOT NULL DEFAULT '',
          whatsapp TEXT UNIQUE,
          email TEXT NOT NULL DEFAULT '',
          document TEXT NOT NULL DEFAULT '',
          cert_valid_until TEXT NOT NULL DEFAULT '',
          tags TEXT NOT NULL DEFAULT '[]',
          active INTEGER NOT NULL DEFAULT 1,
          created_at TEXT NOT NULL,
          updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS templates (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          title TEXT NOT NULL,
          category TEXT NOT NULL CHECK(category IN ('maquininha', 'imposto', 'aviso')),
          body TEXT NOT NULL,
          created_at TEXT NOT NULL,
          updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS reminder_rules (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          name TEXT NOT NULL,
          template_id INTEGER NOT NULL REFERENCES templates(id) ON DELETE CASCADE,
          category TEXT NOT NULL CHECK(category IN ('maquininha', 'imposto', 'aviso')),
          day_of_month INTEGER NOT NULL CHECK(day_of_month BETWEEN 1 AND 28),
          send_time TEXT NOT NULL DEFAULT '00:00',
          target_tag TEXT NOT NULL DEFAULT '',
          active INTEGER NOT NULL DEFAULT 1,
          created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS dispatch_logs (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          rule_id INTEGER REFERENCES reminder_rules(id) ON DELETE SET NULL,
          client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
          template_id INTEGER REFERENCES templates(id) ON DELETE SET NULL,
          category TEXT NOT NULL CHECK(category IN ('maquininha', 'imposto', 'aviso')),
          competence TEXT NOT NULL,
          rendered_message TEXT NOT NULL,
          channel TEXT NOT NULL DEFAULT 'whatsapp_local',
          status TEXT NOT NULL CHECK(status IN ('agendado', 'enviado', 'falhou')),
          error_message TEXT NOT NULL DEFAULT '',
          sent_at TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_dispatch_idempotency
          ON dispatch_logs(rule_id, client_id, competence, status);

        CREATE TABLE IF NOT EXISTS app_settings (
          key TEXT PRIMARY KEY,
          value TEXT NOT NULL DEFAULT '',
          updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS auth_users (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          username TEXT NOT NULL UNIQUE,
          password_hash TEXT NOT NULL,
          created_at TEXT NOT NULL,
          updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS auth_sessions (
          token TEXT PRIMARY KEY,
          user_id INTEGER NOT NULL REFERENCES auth_users(id) ON DELETE CASCADE,
          expires_at TEXT NOT NULL,
          created_at TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_auth_sessions_expires
          ON auth_sessions(expires_at);

        CREATE TABLE IF NOT EXISTS cert_alert_dispatches (
          client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
          cert_valid_until TEXT NOT NULL,
          milestone TEXT NOT NULL,
          sent_at TEXT NOT NULL,
          PRIMARY KEY (client_id, cert_valid_until, milestone)
        );

        CREATE TABLE IF NOT EXISTS client_receipts (
          client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
          competence TEXT NOT NULL,
          status TEXT NOT NULL DEFAULT 'received',
          notes TEXT NOT NULL DEFAULT '',
          received_at TEXT NOT NULL,
          PRIMARY KEY (client_id, competence)
        );
        """
    )

    ensure_client_certificate_columns(conn)
    ensure_client_optional_whatsapp(conn)
    ensure_dispatch_retry_columns(conn)
    ensure_receipt_status_column(conn)
    ensure_rule_send_time_column(conn)
    seed_default_templates(conn)
    ensure_renewal_template(conn)
    conn.commit()
    return conn


def ensure_client_certificate_columns(db: sqlite3.Connection) -> None:
    """Idempotent migration for certificate columns on existing databases."""
    cols = {row["name"] for row in db.execute("PRAGMA table_info(clients)").fetchall()}
    if "document" not in cols:
        db.execute("ALTER TABLE clients ADD COLUMN document TEXT NOT NULL DEFAULT '';")
    if "cert_valid_until" not in cols:
        db.execute("ALTER TABLE clients ADD COLUMN cert_valid_until TEXT NOT NULL DEFAULT '';")


def ensure_client_optional_whatsapp(db: sqlite3.Connection) -> None:
    """Idempotent migration allowing NULL whatsapp in clients while keeping non-null uniqueness."""
    cols = db.execute("PRAGMA table_info(clients)").fetchall()
    wa_col = next((row for row in cols if row["name"] == "whatsapp"), None)
    if wa_col is None or int(wa_col["notnull"] or 0) == 0:
        return

    db.execute("PRAGMA foreign_keys=OFF;")
    db.executescript(
        """
        CREATE TABLE clients_new (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          name TEXT NOT NULL,
          company TEXT NOT NULL DEFAULT '',
          whatsapp TEXT UNIQUE,
          email TEXT NOT NULL DEFAULT '',
          document TEXT NOT NULL DEFAULT '',
          cert_valid_until TEXT NOT NULL DEFAULT '',
          tags TEXT NOT NULL DEFAULT '[]',
          active INTEGER NOT NULL DEFAULT 1,
          created_at TEXT NOT NULL,
          updated_at TEXT NOT NULL
        );
        INSERT INTO clients_new (id, name, company, whatsapp, email, document, cert_valid_until, tags, active, created_at, updated_at)
        SELECT id, name, company, NULLIF(whatsapp, ''), email, document, cert_valid_until, tags, active, created_at, updated_at
        FROM clients;
        DROP TABLE clients;
        ALTER TABLE clients_new RENAME TO clients;
        """
    )
    db.execute("PRAGMA foreign_keys=ON;")


def ensure_dispatch_retry_columns(db: sqlite3.Connection) -> None:
    """Idempotent migration for retry_count and retry index on dispatch_logs."""
    cols = {row["name"] for row in db.execute("PRAGMA table_info(dispatch_logs)").fetchall()}
    if "retry_count" not in cols:
        db.execute("ALTER TABLE dispatch_logs ADD COLUMN retry_count INTEGER NOT NULL DEFAULT 0;")
    db.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_dispatch_retry
          ON dispatch_logs(status, retry_count);
        """
    )


def ensure_receipt_status_column(db: sqlite3.Connection) -> None:
    """Idempotent migration for status column on client_receipts."""
    cols = {row["name"] for row in db.execute("PRAGMA table_info(client_receipts)").fetchall()}
    if "status" not in cols:
        db.execute("ALTER TABLE client_receipts ADD COLUMN status TEXT NOT NULL DEFAULT 'received';")


def ensure_rule_send_time_column(db: sqlite3.Connection) -> None:
    """Idempotent migration for send_time column on reminder_rules."""
    cols = {row["name"] for row in db.execute("PRAGMA table_info(reminder_rules)").fetchall()}
    if "send_time" not in cols:
        db.execute("ALTER TABLE reminder_rules ADD COLUMN send_time TEXT NOT NULL DEFAULT '00:00';")


def seed_default_templates(db: sqlite3.Connection) -> None:
    """Insert 3 initial templates if the templates table is empty."""
    count = db.execute("SELECT COUNT(*) AS count FROM templates").fetchone()["count"]
    if count > 0:
        return

    now = _utc_now_iso()
    defaults = [
        (
            "Cobrança de Extrato de Maquininha",
            "maquininha",
            "Olá {{nome}}! Tudo bem? Aqui é da contabilidade. Passando para lembrar o envio do extrato da maquininha da {{empresa}} referente à competência {{competencia}}. Muito obrigado!",
            now,
            now,
        ),
        (
            "Lembrete de Vencimento de Imposto",
            "imposto",
            "Olá {{nome}}, lembrete importante: a guia de imposto ({{tipo}}) da {{empresa}} referente a {{competencia}} vence em {{vencimento}}. Qualquer dúvida estamos à disposição!",
            now,
            now,
        ),
        (
            "Aviso Avulso Geral",
            "aviso",
            "Olá {{nome}} ({{empresa}}), segue um comunicado importante da contabilidade referente a {{competencia}}. Por favor, nos retorne se precisar de apoio.",
            now,
            now,
        ),
    ]
    db.executemany(
        """
        INSERT INTO templates (title, category, body, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        defaults,
    )


def ensure_renewal_template(db: sqlite3.Connection) -> None:
    """Ensure the default A1 Certificate renewal template exists."""
    title = "Renovação de Certificado A1"
    existing = db.execute("SELECT id FROM templates WHERE title = ?", (title,)).fetchone()
    if existing:
        return

    now = _utc_now_iso()
    db.execute(
        """
        INSERT INTO templates (title, category, body, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            title,
            "aviso",
            "Olá {{nome}}! Tudo bem? Aqui é da contabilidade. Identificamos que o Certificado Digital A1 da {{empresa}} vence em {{vencimento}}. Podemos agendar a renovação para evitar bloqueios na emissão de notas e obrigações?",
            now,
            now,
        ),
    )
