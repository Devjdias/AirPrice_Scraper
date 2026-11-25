# Extraction validation (November 18, 2026)

This directory contains the protocol and recorded results of the November 18, 2026 extraction check. It documents how collected fares and flight times were compared with the portal. It is a study supplement, not a dependency for running AirPrice.

The [validation protocol](2026-11-18/VALIDATION_PROTOCOL.md) describes the historical design, comparison criteria, and analysis scope. The historical source bundle, including `scripts/preparar_conferencia.py`, attempt logging, and `MUDANCAS_v-realchrome.md`, is retained separately from this distribution. These records do not establish equivalence between the current collector and the May or November source versions.

## Results

- 16 queries (4 routes; 7- and 30-day windows) and 22 browser attempts in the reported analysis: 13 with price and 9 associated with HTTP 403. Runs started with the Clean profile; fallback attempts used Incognito. The query table contains 13 final Clean profiles and 3 Incognito profiles.
- 12 of the 13 priced queries were checked manually in a regular browser, 6 to 76 min later (median 11). Fare and times matched in 12/12.
- The published comparison table reports that the collected fare was the lowest option in the saved HTML in 13/13 priced queries. The original HTML is not included, so this comparison cannot be independently repeated from this package.

`tentativas_validacao.csv` contains 24 attempt rows: 22 in the reported analysis and 2 from an initial interrupted run (`rodada = inicial interrompida`). Four of the 22 analysis rows are marked as reconstructed from Excel and HTML because they were absent from the original attempt CSV; their HTTP status and duration are blank. The 9 HTTP 403 attempts in the analysis retain the recorded status `sem_preco`, with blocking described in `desfecho`.

Saved HTML pages and screenshots are not included in this distribution. The published tables retain their comparison results and evidence filenames.

## Files (`2026-11-18/`)

- `resultados_por_consulta.csv`: one row per query, comparing the collected fare, the saved HTML, and the manual check.
- `tentativas_validacao.csv`: one row per browser attempt.
- `resumo_numeros.csv`: summary figures.
- `conferencia_VALID_20261118.xlsx`: the filled-in historical checking workbook.
- `VALIDATION_PROTOCOL.md`: study design, comparison procedure, criteria, and limitations.

CSV files use `;` as separator and UTF-8 encoding.

The workbook is preserved as a historical record. Its `resumo` sheet groups the nine portal-block outcomes under `bloqueado`, whereas `tentativas` preserves their original `sem_preco` status. Its `instrucoes` sheet retains the historical claim about unchanged parsing; that claim does not describe the current collector. Formula results may need recalculation in Excel; the CSV summaries provide the published values independently.

## Column names

Column names and categorical values are in Portuguese, as written by the tool. Main columns:

| Column | Meaning |
|---|---|
| `consulta` | query id |
| `execucao` | run type (`manual` / `agendador` = scheduler) |
| `data_hora_coleta`, `data_hora_local` | collection timestamp (machine clock, UTC−5) |
| `origem`, `destino`, `data_voo` | origin, destination, flight date |
| `dias_antecedencia` | days ahead |
| `tentativa` | attempt (T1/T2) |
| `modo_privacidade` | browsing profile ("Sem cookies (perfil limpo)" = Clean; "Incognito" = fallback profile) |
| `preco_coletado`, `saida_coletada`, `chegada_coletada` | collected fare (BRL), departure, arrival |
| `html_*` | values read from the saved HTML (number of cards, lowest fare, times) |
| `print_arquivo` | screenshot file name (not published) |
| `data_hora_conferencia` | time of the manual check |
| `preco_site`, `saida_site`, `chegada_site` | fare and times seen on the site |
| `*_confere` | match (`SIM` = yes, `NAO` = no) |
| `min_ate_conferir` | minutes between collection and check |
| `observacoes` | notes |
| `status` | recorded attempt status; this file contains `sucesso` (success) and `sem_preco` (no price), including the HTTP 403 attempts |
| `http_api_ofertas` | HTTP status of the portal's offers API |
| `desfecho` | outcome of the attempt |
| `origem_registro` | original attempt CSV or reconstruction from Excel and HTML |
| `rodada` | manual run, scheduler run, or initial interrupted run |
