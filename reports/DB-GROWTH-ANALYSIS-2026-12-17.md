# Porque cresce a BD? — análise 2026-12-17 (read-only)

**Resposta curta:** não há duplicação. O crescimento é **ingestão automática
contínua** (scraper + Phase 1 correm sozinhos) e **falta de retenção**; o
volume de 879 MB é pequeno para dados multi-cidade sempre-ligados.

## 1. Tamanhos (742 MB)

| Tabela | Tamanho |
|---|---:|
| leads (246.766) | 200 MB |
| lead_case_history (504.458) | 172 MB |
| opportunity_workflow (29.935) | 69 MB |
| índices `leads` | ~150 MB |

## 2. Sem duplicados

- `lead_case_history`: 504.458 linhas = **504.458 pares (lead_id, external_id)
  distintos**; também distintos por `opened_at`. Zero duplicação.
- `leads`: em cada fonte `COUNT(*) = COUNT(DISTINCT external_id)` (311 146.935;
  hpd 65.146; dob 21.937; permit 12.465).
- O lead 88381 com 889 entradas é um edifício com **889 violações HPD
  distintas** (não repetições).

## 3. O que cresce e porquê

- Scraper corre **5–8×/dia** (cron GitHub 4× + watchdog), mesmo sem ninguém
  a mexer: `scraper_runs` soma 1.200–2.300 leads/dia só do 311 nacional;
  HPD/DOB/permits/Phase 1 acrescentam o resto.
- **Pico de novembro (HPD NYC):** 62.744 leads HPD desde 1/11, dos quais
  **58.045 com `date_reported` em novembro** (lotes de ~8.400/dia em
  19, 20, 22, 24, 25, 26 e 29/11). Depois disso, HPD ~20–35/dia.
- **311:** 41.888 (nov) + 28.554 (dez até 17) criados desde 1/11.
- **Histórico:** 5.500–10.900 linhas/dia; média 2,7 por lead; HPD = 132.165.
- **Oportunidades:** 19.188 em nov + 10.747 em dez (~1.000/dia), com
  `source_payload` (0,6–2,6 KB/linha). `opportunity_workflow.prune_old(90)`
  existe mas **não é chamado por nenhum scheduler** — cresce para sempre.
- `leads` e `lead_case_history` não têm retenção.

## 4. Conclusões / opções

1. **Imediato:** redimensionar o volume Railway (2–5 GB). 879 MB não serve.
2. **Curto prazo:** agendar `opportunity_workflow.prune_old(90)` (liberta
   tabela + payload); opcional pruning de `voice_tts_cache`.
3. **Médio prazo:** retenção/arquivo de `lead_case_history` e leads fechados
   (ex.: 12–18 meses), ou `VACUUM` periódico após pruning.
4. Se o volume de HPD/311 não for desejado a esta escala, baixar limites/frequência
   do scraper (hoje 5–8 runs/dia).
