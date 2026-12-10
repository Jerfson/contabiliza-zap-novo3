"""CLI tool to generate Ed25519 keypairs and issue offline CZ1 licenses."""

from __future__ import annotations

import argparse
import base64
from datetime import datetime, timedelta, timezone
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from app.services.licensing import sign_license_payload


def cmd_keygen(out_path: Path) -> None:
    priv = Ed25519PrivateKey.generate()
    priv_pem = priv.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    pub_raw = priv.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    pub_b64 = base64.b64encode(pub_raw).decode("ascii")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(priv_pem)
    print(f"Chave privada salva em: {out_path}")
    print("GUARDE ESTE ARQUIVO EM LOCAL SEGURO E NUNCA ENVIE AO CLIENTE.")
    print(f"\nCole esta chave pública em app/services/licensing.py (DEFAULT_PUBLIC_KEY_B64):")
    print(pub_b64)


def cmd_issue(priv_path: Path, hwid: str, licensee: str, days: int | None) -> None:
    priv_pem = priv_path.read_bytes()
    now = datetime.now(timezone.utc)
    expires_at = (now + timedelta(days=days)).isoformat() if days is not None else None
    payload = {
        "hwid": hwid.strip().upper(),
        "licensee": licensee.strip(),
        "type": "trial" if days is not None else "lifetime",
        "issued_at": now.isoformat(),
        "expires_at": expires_at,
    }
    token = sign_license_payload(payload, priv_pem)
    print(f"Licença gerada ({payload['type']}) para {payload['hwid']}:")
    print(token)


def main() -> None:
    parser = argparse.ArgumentParser(description="Gerador de licenças offline ContabilizaZap")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_kg = sub.add_parser("keygen", help="Gera par de chaves Ed25519")
    p_kg.add_argument("--out", default="secrets/private_license_key.pem", help="Caminho da chave privada")

    p_is = sub.add_parser("issue", help="Emite chave de licença para um HWID")
    p_is.add_argument("--key", default="secrets/private_license_key.pem", help="Caminho da chave privada")
    p_is.add_argument("--hwid", required=True, help="HWID exibido na tela do cliente")
    p_is.add_argument("--licensee", required=True, help="Nome do escritório/cliente")
    p_is.add_argument("--days", type=int, default=None, help="Validade em dias (omitir para vitalícia)")

    args = parser.parse_args()
    if args.cmd == "keygen":
        cmd_keygen(Path(args.out))
    elif args.cmd == "issue":
        cmd_issue(Path(args.key), args.hwid, args.licensee, args.days)


if __name__ == "__main__":
    main()
