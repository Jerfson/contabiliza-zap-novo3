# Rastreabilidade de Bugs (Reversa Bugs)

> Espelho gerado automaticamente a partir de `_reversa_bugs/`.

| Contexto | # | ID | Título | Status | Spec |
|---|---|---|---|---|---|
| `provedores-whatsapp` | 1 | `BUG-20261130-EV50` | Evolution API local retorna HTTP 500 por ausência de schema Prisma no PostgreSQL portátil | resolved (DONE) | `_reversa_sdd/addenda/bug-BUG-20261130-EV50-v001.md#RF-RUNTIME-01` |
| `provedores-whatsapp` | 2 | `BUG-20261130-EV40` | Criação de instância na Evolution API local falha com HTTP 400 por falta de DATABASE_SAVE_DATA_INSTANCE=true | resolved (DONE) | `_reversa_sdd/addenda/bug-BUG-20261130-EV40-v001.md#RF-RUNTIME-02` |
| `empacotamento-desktop` | 3 | `BUG-20261130-NK90` | Build Nuitka falha por conflito de --include-package=webview com o plugin pywebview | resolved (DONE) | `_reversa_sdd/addenda/bug-BUG-20261130-NK90-v001.md#RF-PACK-01` |

| `empacotamento-desktop` | 4 | `BUG-20261201-RP4M` | Instância órfã do PostgreSQL em pgsql_data impede reinicialização do runtime local | resolved (DONE) | `_reversa_sdd/addenda/016-distribuicao-local-segura.md#resumo-da-entrega` |

| `provedores-whatsapp` | 5 | `BUG-20261201-QR7K` | Evolution API local não gera QR Code porque Baileys usa versão desatualizada do WhatsApp Web | resolved (DONE) | `_reversa_sdd/addenda/bug-BUG-20261201-QR7K-v001.md#RF-RUNTIME-03` |

| `empacotamento-desktop` | 7 | `BUG-20261203-DG7K` | Instalador seleciona python.exe bloqueado pelo Device Guard ou de venv de terceiros | resolved (DONE) | `_reversa_sdd/addenda/bug-BUG-20261203-DG7K-v001.md#deteccao-de-python-no-instalador` |

| `empacotamento-desktop` | 8 | `BUG-20261203-PP8M` | Instalador invoca .venv\Scripts\pip.exe bloqueado pelo Device Guard em vez de python.exe -m pip | resolved (DONE) | `_reversa_sdd/addenda/bug-BUG-20261203-PP8M-v001.md#instalacao-de-dependencias-no-venv` |

| `empacotamento-desktop` | 9 | `BUG-20261203-KL09` | Gerador de licença falha quando secrets/private_license_key.pem não existe e keygen não cria a pasta secrets | resolved (DONE) | `_reversa_sdd/addenda/bug-BUG-20261203-KL09-v001.md#comportamento-esperado` |
| `clientes` | 11 | `BUG-20261213-WP12` | normalize_whatsapp aceita numero brasileiro de 12 digitos sem DDI 55 e Evolution API exibe JSON bruto quando exists=False | resolved (DONE) | `_reversa_sdd/sdd/client-management.md#ec-01-whatsapp-em-formato-variado` |