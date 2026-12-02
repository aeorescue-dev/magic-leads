# Scraper — portal de Boston indisponível e ruído do workflow (2026-12-02)

**Incidente:** `data.boston.gov` (OpenGov CKAN) devolveu a **status page em HTML**
(“Major Outage / service interruption”) em vez de JSON. O scraper recebeu 0
linhas em 4 runs consecutivas, o circuit breaker abriu e o run passou a
`partial`; o workflow do GitHub falhava e enviava email a cada ciclo.

- Último run `success`: 2026-12-01 17:21–18:40Z.
- Boston `last_success_at`: 2026-12-01T17:27Z; watermark em `2026-11-30`.
- NYC/Chicago/Dallas saudáveis; sem corrupção de dados.

## Alterações

1. **Deteção de portal indisponível** (`_ckan_get`):
   - `content-type: text/html` ou corpo a começar por `<!doctype html`/`<html`
     → `RuntimeError("portal_unavailable: …")`;
   - resposta sem JSON → `portal_unavailable` (em vez de erro genérico).
2. **Nota e log do run** passam a distinguir:
   - `DEGRADADO: Boston (portal indisponível)`
   - `(sem registos)` · `(circuit breaker)` · `(erro)`
   - log `PORTAL EXTERNO INDISPONÍVEL` quando aplicável.
3. **Workflow `scraper.yml`**:
   - `partial` → `::warning` + **exit 0** (annotação com nota/causa);
   - `error` → `::error` + **exit 1** (falha real);
   - `/api/scraper/status` chamado com `X-Cron-Secret` para devolver
     `last_run.note/error` só ao workflow (público continua minimalista).
4. **Teste time-bomb** de `system_health` corrigido (datas relativas a agora).

## Segurança

- Sem alterações a voz/SMS; `VOICE_FREEZE=1` mantido.
- Control Tower continua a sinalizar `ingest` degradado; o workflow deixa de
  duplicar o alerta por email durante outages externos.
- Boston recupera sozinho quando o portal voltar (circuit breaker + watermark).
