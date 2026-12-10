# Data Delta: Cadência Anti-Banimento 20–60s com Pausa de 5 Minutos

> Identificador: `018-cadencia-lote-20-60s-pausa-5m`
> Data: `2026-12-10`

## Alterações de schema SQLite

Nenhuma tabela, coluna ou chave em `app_settings` é adicionada, alterada ou removida.

## Alterações de estado em memória (`AdHocJobManager`)

| Campo | Tipo | Valor inicial | Descrição |
|---|---|---|---|
| `delay_remaining_seconds` | `int` | `0` | Segundos restantes do intervalo atual (`20–60s`) ou da pausa de bloco (`300s`), atualizado a cada segundo durante a espera e zerado ao iniciar envio ou finalizar. |
