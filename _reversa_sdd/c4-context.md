# Diagrama C4 — Contexto (Nível 1) — balcão (ContabilizaZap)

> Gerado pelo **Architect** (Reversa) em 2026-11-27.

```mermaid
flowchart TB
  Operator["👤 Operador Contábil\n(Escritório de Contabilidade)"]
  System["📦 ContabilizaZap (balcão)\nSistema Web Node.js + SQLite\nGestão de clientes, templates,\nregras mensais e certificados A1"]
  Evolution["🔌 Evolution API v2\nGateway WhatsApp REST"]
  Smtp["📧 Servidor SMTP\nEnvio de e-mails transacionais"]
  WhatsApp["💬 WhatsApp Web / Mobile\nAbertura direta via links wa.me"]

  Operator -->|"Acessa SPA / API REST\n(HTTP/JSON + Cookie balcao_session)"| System
  System -->|"Dispara mensagens e verifica instância\n(HTTPS + header apikey)"| Evolution
  System -->|"Envia cópia simultânea por e-mail\n(TCP / STARTTLS / TLS)"| Smtp
  Operator -.->|"Disparo manual assistido\n(links wa.me gerados no modo local)"| WhatsApp
```
