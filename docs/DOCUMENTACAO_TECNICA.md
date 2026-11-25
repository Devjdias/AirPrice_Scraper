# Technical Documentation and System Architecture

This document describes the code included in this folder. The May 2026 dataset and November 2026 validation are historical materials; they do not establish that the current source is identical to the versions that produced them. See [dataset notes](../data/README.md) and [validation notes](../validation/README.md).

## 1. Architecture

- **Interface:** `tkinter`, `ttk`, `scrolledtext`, and `tkcalendar` provide manual collection, scheduling, history, settings, and execution logs.
- **Execution:** collection and scheduler tasks run in background threads through `start_thread()`.
- **Browser:** a separate Chrome process is controlled through Selenium's `AttachedChrome` driver and a local debugging port.
- **Persistence:** records are normalized with `pandas` and saved as Excel files with `openpyxl`. Google Sheets upload uses `gspread` and a Service Account when configured.
- **Evidence:** screenshots and compressed HTML can be saved in `LOGS/`. HTML is normally removed during the collection cleanup flow.

## 2. Modules

| Module | Responsibilities |
|---|---|
| `scraper_passagens.py` | Route configuration, Chrome discovery and lifecycle, orchestration, scheduler, Excel export, Google Sheets upload, evidence cleanup, and GUI classes. |
| `latam_scraper.py` | `scrape_latam()`, LATAM page-state detection, card discovery, fare and flight-time extraction. |
| `scrapers_utils.py` | Price normalization, lowest-price selection, record construction, cancellation, time-window labels, and local HTML hashes. |
| `coleta_tcc.py` | Terminal execution over all registered routes and the 7-, 15-, 30-, and 90-day windows. It imports the main module and still requires its GUI dependencies. |

## 3. Collection flow

1. The GUI, scheduler, or academic script supplies a configuration with the routes, flight date, profile, user-agent label, repetitions, and experiment ID.
2. `run_routes_sequentially()` iterates over routes; `run_platforms_sequentially()` selects the implemented platform, LATAM.
3. `run_experiment()` creates a browser and calls `scrape_latam()`, with up to two browser attempts per repetition when no result is obtained. A second attempt requested with the Clean profile uses Incognito.
4. The scraper opens the LATAM results URL, handles cookie banners, looks for blocking/error states and flight cards, and selects the lowest valid extracted fare and its times.
5. Results from successful repetitions are accumulated. If the whole experiment returns no records and `record_no_data=True`, the orchestrator creates one row without a fare. It does not create one empty row for every failed repetition.
6. `save_and_upload()` writes Excel first, optionally uploads to Google Sheets, and then calls HTML cleanup. An experiment without records also calls HTML cleanup.
7. The driver, browser process, and temporary profile are closed or removed in the experiment's cleanup block.

## 4. Chrome configuration

`_find_chrome()` checks `[CHROME] path` in `config/config.ini`, common installation paths, and the Windows registry or executable search path. A valid explicit path takes priority; otherwise, detected version numbers are used to choose among installations.

`create_driver()` starts Chrome with a fresh profile in the operating system's temporary directory, a local debugging port, and a `1366x900` window. Selenium attaches to that browser. During navigation, `open_url_detached()` disconnects ChromeDriver, opens the URL through the debugging endpoint, waits, and reconnects to read the page.

- **Clean and Normal:** both start with a new profile. `Normal (com cookies)` does not reuse cookies from previous collections or the operator's usual Chrome profile.
- **Incognito:** uses a new profile and adds `--incognito`.
- **User agent:** both current `USER_AGENTS` entries are `None`; Chrome uses its native user agent. `user_agent_label` records the selected label, not the actual browser UA string.
- **`headless=True`:** adds off-screen positioning and minimized-window options. This is a regular Chrome window, not Chrome's `--headless` mode. A graphical desktop may still be required.
- **Proxy:** an optional server is passed through `--proxy-server`. The parser accepts one entry per line. Authenticated proxies are not configured through a dedicated authentication flow.
- **Timeouts:** page-load and script timeouts are set to 60 and 15 seconds after attachment.

ChromeDriver discovery is handled by Selenium; initial use may require a compatible driver download. Image loading is not explicitly disabled.

## 5. LATAM extraction

The scraper builds a one-way economy URL for one adult:

```text
https://www.latamairlines.com/br/pt/oferta-voos?origin=ORIGIN&outbound=DATE...&destination=DESTINATION...
```

It uses primary and alternative selectors, interruptible waits, retry controls, and text fallbacks for fares and flight times. Blocking indicators and LATAM slow/error or unavailability pages are logged. A missing fare may result from a block, page changes, browser errors, or a lack of offers; the exported empty row does not distinguish these causes.

The extraction selects the lowest accepted price among the cards it finds, not a guarantee about every offer available on the portal. The generic selector extractor rejects prices below R$ 10; LATAM's textual fallback rejects values below R$ 80. These are implementation thresholds, not evidence that a fare is commercially valid. When prices tie, the first matching card is retained.

Price extraction prioritizes complete currency amounts over child fragments and matches textual fares without discarding cents. Offline regression checks are in `tests/test_price_extraction.py`. These checks do not validate the live portal or retroactively change the historical datasets.

## 6. Exported schema

`normalize_dataset_columns()` adds missing fields and exports these 17 columns in order, dropping additional internal fields:

```text
id_coleta, data_hora_local, janela_horario, plataforma, url_consultada,
origem, destino, data_voo, dias_antecedencia, preco_brl, hora_saida,
hora_chegada, modo_privacidade, user_agent_label, captcha_detectado,
dia_semana_busca, experimento_id
```

Field names remain in Portuguese for compatibility with existing datasets.

- `data_hora_local` uses the computer's local clock without a stored time zone. The historical data documents UTC-5; the application does not enforce that offset.
- `dias_antecedencia` is calculated as `(flight_date_at_midnight - current_time).days`. For a flight selected 7 calendar days ahead, a collection after midnight normally stores 6. The May dataset's intended windows are recovered as `dias_antecedencia + 1`; this legacy calculation is retained in the present code.
- Priced and empty rows use different ID formats and time-window labels. Empty rows use `Madrugada`, `Manha`, `Tarde`, or `Noite`; priced rows use labels such as `manha (06-12h)`.
- `captcha_detectado` is initialized to `False` in exported records. A block returning no data is not propagated to the orchestrator's empty row, so this field cannot measure block frequency.
- A failed experiment's empty row records the requested profile, even if a second browser attempt used Incognito.
- Departure and arrival are portal strings without date or time-zone fields; they are not converted to the collection computer's time zone.

## 7. Excel and Google Sheets

`save_excel()` writes `DADOS_BRUTOS/passagens_<experiment_id>_<timestamp>.xlsx`.

When `arquivo_credenciais` and `id_planilha` are configured, `upload_to_google_sheets()` authenticates the Service Account, opens the spreadsheet by ID, finds or creates the worksheet, writes a header if empty, and writes new rows after existing content. Existing worksheet headers are not migrated or validated, and repeated uploads are not deduplicated.

Excel is written before the upload attempt. Missing credentials skip upload. A failed upload leaves the local Excel file available for a later manual upload through History. Relative credential paths are interpreted from the process working directory; run commands from the project root or use an absolute path.

## 8. Evidence and cleanup

`[ANTIDETECT]` supports:

- `humanize`: delays within the scraper and between repetitions; route-to-route and scheduler interval waits also occur independently of this flag.
- `screenshot`: captures failed or empty attempts while the driver session is usable.
- `save_html`: saves the page to `.html.gz` and calculates an MD5 digest.

HTML cleanup normally runs after local persistence, including when Google Sheets is disabled or upload fails. It also runs when an experiment produces no exported rows. A successful upload currently triggers an additional cleanup pass, so a subsequent log can report that a file was already removed. There is no `keep_html` setting in this version.

`remove_html_log()` compares the expected hash when one is available and preserves the file on mismatch. If the expected hash is empty, deletion can proceed without comparison. MD5 is a local change check here, not a security guarantee or proof of authenticity. Interrupted runs or cleanup failures can leave artifacts in `LOGS/` or the system temporary directory.

Screenshots and HTML may contain browsing information. Their existence is not authorization to include them in a public archive.

## 9. Scheduler and academic execution

The scheduler runs cycles until `stop_event` is set. Each cycle computes a flight date for each configured advance window, runs selected routes with no-data recording enabled, and waits for the configured interval plus random jitter. The minimum interval wait is 60 seconds and starts after the cycle finishes.

`coleta_tcc.py` runs all four routes for `[7, 15, 30, 90]`, with LATAM, one repetition, the Clean profile, `headless=True` (minimized/off-screen Chrome), and `record_no_data=True`. It records observed fares for selected windows rather than identifying a best purchase date.

## 10. Diagrams and historical materials

- [Use cases](../data/use-case-diagram.pdf).
- Class diagram: [PNG](../data/diagrama_classes.png), [PDF](../data/class-diagram.pdf).
- [Conceptual sequence](../data/sequence_diagram.png).
- [Historical detailed sequence](../data/sequence-diagram-full.pdf); this is a different diagram from the conceptual PNG.
- [Simplified sequence](../data/diagram_sequence.png).
- [Architecture overview](../data/architecture.pdf).

These diagrams and GUI screenshots are supporting illustrations. The class diagrams retain Portuguese names such as `ExperimentoPage`, `AgendadorPage`, `HistoricoPage`, and `ConfigPage`; the current classes are `ExperimentPage`, `SchedulerPage`, `HistoryPage`, and `SettingsPage`. `LatamScraper` and `ScrapersUtils` in the diagrams represent modules, not implemented Python classes. The detailed sequence shows `driver.get()` and cleanup only after confirmed upload, while the current code uses detached navigation and also cleans up without upload.

The current flow is:

```mermaid
flowchart TD
    A[GUI, scheduler, or academic script] --> B[Routes and LATAM experiments]
    B --> C[Fresh Chrome process and temporary profile]
    C --> D[Detached navigation, then Selenium attachment]
    D --> E[Find flight cards and extract lowest accepted fare]
    E --> F{Record returned?}
    F -- No, attempt available --> C
    F -- Yes --> G[Accumulate records]
    F -- No, attempts exhausted --> H[Optional empty row]
    G --> I[Save Excel]
    H --> I
    I --> J[Optional Google Sheets upload]
    J --> K[Clean up transient HTML]
```

When no records are available and empty-row recording is disabled, Excel and upload are skipped and HTML cleanup still runs.

The [November protocol](../validation/2026-11-18/VALIDATION_PROTOCOL.md) describes the historical validation design, comparison criteria, and recorded outcomes. The public supplement contains the result CSVs and checking workbook. The original validation code, helper, patch, and development instructions remain in a separate historical archive; the current collector does not provide that version's attempt-logging wrapper or an HTML-retention setting.

`scripts/fig4_profile_hour.py` and `scripts/fig5_route_window.py` generate the two study figures and associated statistics from the supplied May workbook. Install their additional dependencies with `pip install -r scripts/requirements.txt`, then run each script from the project root. They write `grafico_hora_privacidade_id_print.pdf` and `grafico_decaimento_antecedencia.pdf` to the working directory. Their plotting titles use calculated p-values. See the [analysis notes](../data/README.md) for the exact statistics printed and the scope of reproducibility.

## 11. Packaging and verification

From the project root on Windows:

```powershell
python -m unittest discover -s tests -v
powershell -NoProfile -File scripts\build_submission_zip.ps1
```

The builder creates `scripts/airprice-software.zip` from an explicit list of source files, tests, documentation, and public supplements. It includes `PACKAGE_CONTENTS.txt` with SHA-256 hashes. Local configuration, credentials, raw collection outputs, logs, browser profiles, caches, and existing ZIPs are excluded. See [SECURITY.md](../SECURITY.md).
