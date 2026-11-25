# ✈️ AirPrice — Airfare Scraper

> Python system for automated LATAM airfare collection, with local Excel export and optional Google Sheets upload.

The project was developed to support academic analyses of airfare variation, especially across advance-purchase windows. It can be operated through the graphical interface or through the standardized collection script.

## ✨ Main Features

- **Graphical interface:** GUI implemented with `tkinter`, `ttk`, `scrolledtext`, and `tkcalendar`, supporting manual collection, scheduling, file history, credential settings, and a visual execution log.
- **LATAM collection:** browser automation with `Selenium WebDriver` and Chrome.
- **Minimized execution:** **Minimize/off-screen Chrome** starts a regular Chrome window minimized and positioned off-screen; it does not use Chrome's headless mode.
- **Scheduler:** automatic cycles over selected routes, configurable advance-purchase windows, interval, and jitter.
- **Academic collection:** `coleta_tcc.py` runs all registered routes for the 7-, 15-, 30-, and 90-day windows.
- **Local export:** generation of `.xlsx` files in `DADOS_BRUTOS/`.
- **Google Sheets:** optional upload through `gspread` and a Service Account.
- **Execution evidence:** optional screenshots and compressed raw HTML stored in `LOGS/`.
- **Browser configuration:** fresh temporary profiles, optional Incognito mode, the installed Chrome's native user agent, humanized waits, and optional proxy support. The user-agent labels are retained as collection metadata.

## 🧩 Requirements

- Python 3.10 or later.
- Google Chrome installed.
- A graphical desktop session, including when minimized execution is selected.
- Internet access.
- Optional: a Google Cloud Service Account for Google Sheets integration.

## 🚀 Installation

Clone the [repository](https://github.com/Devjdias/AirPrice_Scraper), or use an extracted copy of the project:

```bash
git clone https://github.com/Devjdias/AirPrice_Scraper.git
cd AirPrice_Scraper
```

On Windows, open a terminal in the project directory and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r config\requirements.txt
```

On Linux/macOS, install Google Chrome first. On Linux distributions that do not provide `tkinter` by default, also install the corresponding system package, such as `python3-tk` on Ubuntu/Debian. Then run:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r config/requirements.txt
```

## ▶️ Running AirPrice

### Graphical Interface

```powershell
python src\scraper_passagens.py
```

The GUI supports manual collection, scheduler configuration, credential settings, execution-evidence options, and the upload of historical files to Google Sheets.

### Standardized Academic Collection

```powershell
python src\coleta_tcc.py
```

This script runs all routes registered in `AVAILABLE_ROUTES` for the `[7, 15, 30, 90]` advance-purchase windows, with one repetition per route and no-data recording enabled. It sets `headless=True`, which currently minimizes and moves the Chrome window off-screen.

## 📑 Paper Materials (ACDSA 2027)

- [May 2026 dataset](data/flight_data_may2026.xlsx): 7,745 recorded queries, including 6,758 with price. See [data/README.md](data/README.md).
- [November 2026 validation records](validation/README.md): 16 queries and 22 attempts in the reported analysis. The attempt file contains 24 rows, including two initial interrupted attempts outside that analysis.
- `scripts/fig4_profile_hour.py`: Figure 4, price comparisons by browsing profile, and the standardized-price Kolmogorov-Smirnov D statistic.
- `scripts/fig5_route_window.py`: Figure 5, price comparisons by advance window, and Dunn pairwise tests with Bonferroni correction.
- `scripts/build_submission_zip.ps1`: builds the distribution archive.

The labels `v-may2026` and `v-validation-nov2026` appear in the historical study materials. Their source snapshots and Git history are not bundled in this folder, and the labels have not been verified against published releases. The current source includes later corrections; the supplied datasets remain historical records.

To generate the figures from the supplied dataset, run from the project root:

```powershell
pip install -r scripts\requirements.txt
python scripts\fig4_profile_hour.py
python scripts\fig5_route_window.py
```

The scripts write `grafico_hora_privacidade_id_print.pdf` and `grafico_decaimento_antecedencia.pdf` to the working directory. Each accepts an optional Excel file path as its first argument. These analyses read the dataset without changing it. See [data/README.md](data/README.md) for their scope.

## 🎬 Video Demonstration

A demonstration of the graphical interface is available at:

[Watch the demonstration video](https://drive.google.com/drive/folders/18RNDDT9tIu_Wuykjsu_6VHyUBm1ZQZV1)

## ⚙️ Configuration

The local configuration file is:

```text
config/config.ini
```

Create it from the template:

```powershell
copy config\config.example.ini config\config.ini
```

Example:

```ini
[GSHEETS]
arquivo_credenciais = credentials/your-service-account-key.json
id_planilha = YOUR_SPREADSHEET_ID
nome_aba = Dados

[ANTIDETECT]
humanize = True
save_html = False
screenshot = False

[PROXY]
enabled = False
list =
```

To use Google Sheets, create a Service Account in Google Cloud, download its JSON credential file, and share the target spreadsheet with the Service Account email address.

If Chrome is installed in a custom location, add `[CHROME]` with `path` set to the browser executable in the local configuration. Each browser run uses a fresh temporary profile, including the mode labeled `Normal (com cookies)`; cookies are not carried between runs.

## 📤 Generated Outputs

- `DADOS_BRUTOS/`: Excel files generated for each experiment.
- `LOGS/`: screenshots and compressed raw HTML. Chrome profiles are created in the operating system's temporary directory and removed when the collection finishes.
- Google Sheets: when configured, rows are appended to the selected worksheet.

When `save_html=True`, the system stores HTML as `.html.gz` and computes an MD5 checksum for local file comparison. The cleanup routine checks the recorded checksum when available and removes transient HTML after data persistence, including when only Excel is used. Screenshots are retained. The checksum does not provide protection against deliberate tampering.

## 📂 Project Structure

```text
AirPrice/
|
|-- config/
|   |-- config.example.ini
|   `-- requirements.txt
|
|-- src/
|   |-- scraper_passagens.py
|   |-- latam_scraper.py
|   |-- scrapers_utils.py
|   `-- coleta_tcc.py
|
|-- docs/
|   `-- DOCUMENTACAO_TECNICA.md
|
|-- data/
|   |-- README.md
|   |-- flight_data_may2026.xlsx
|   |-- architecture.pdf
|   |-- use-case-diagram.pdf
|   |-- class-diagram.pdf
|   |-- diagrama_classes.png
|   |-- diagram_sequence.png
|   |-- sequence-diagram-full.pdf
|   |-- sequence_diagram.png
|   |-- home.png
|   |-- manual.png
|   |-- scheduler.png
|   `-- settings.png
|
|-- scripts/
|   |-- fig4_profile_hour.py
|   |-- fig5_route_window.py
|   |-- requirements.txt
|   `-- build_submission_zip.ps1
|
|-- tests/
|   `-- test_price_extraction.py
|
|-- validation/
|   |-- README.md
|   `-- 2026-11-18/
|       |-- VALIDATION_PROTOCOL.md
|       |-- resultados_por_consulta.csv
|       |-- tentativas_validacao.csv
|       |-- resumo_numeros.csv
|       `-- conferencia_VALID_20261118.xlsx
|
|-- DADOS_BRUTOS/ (created at runtime; ignored by Git)
|-- LOGS/ (created at runtime; ignored by Git)
|
|-- README.md
|-- SECURITY.md
`-- LICENSE
```

## 🧱 Code Modules

- `scraper_passagens.py`: graphical interface, WebDriver creation, collection orchestration, scheduler, Excel persistence, and Google Sheets upload.
- `latam_scraper.py`: LATAM-specific scraper responsible for opening the page, locating flight cards, and extracting the lowest valid fare.
- `scrapers_utils.py`: price normalization, record construction, ID generation, interruptible sleeps, and HTML hashing/cleanup utilities.
- `coleta_tcc.py`: methodological execution over all routes and advance-purchase windows used in the study.

## 📖 Technical Documentation

For architecture, execution flow, dataset structure, evidence handling, and current limitations, see:

[Technical Documentation](docs/DOCUMENTACAO_TECNICA.md)

## 📖 UML Modeling

The technical documentation references the following diagrams under `data/`:

- 📊 **Use Case Diagram** ([pdf](data/use-case-diagram.pdf)): operator interactions with the tool, including manual collection, scheduling, history/re-upload to Google Sheets, and settings.
- 🏗️ **Class Diagram** ([png](data/diagrama_classes.png) · [pdf](data/class-diagram.pdf)): structural overview of the application, including `ScraperApp`, its Tkinter pages, and collection orchestration. LATAM extraction is implemented by the function `latam_scraper.scrape_latam()`.
- 🔄 **Conceptual sequence** ([png](data/sequence_diagram.png)): collection, evidence handling, and persistence overview.
- 🔄 **Historical detailed sequence** ([pdf](data/sequence-diagram-full.pdf)): an earlier collection flow, including earlier function names and cleanup assumptions.
- 🔄 **Sequence Diagram (simplified)** ([png](data/diagram_sequence.png)): overview from User → GUI → Scheduler → Collection Module → LATAM → Google Sheets.

The diagrams are supplementary study materials. See the technical documentation and current source for browser launch details and later corrections.

## 🗂️ Supplementary Materials

- [Dataset](data/flight_data_may2026.xlsx): complete dataset of the May 2026 collection used in the paper.
- [Architecture diagram](data/architecture.pdf): overview of software modules and their relationships.
- GUI screenshots: [home](data/home.png), [manual collection](data/manual.png), [scheduler](data/scheduler.png), and [settings](data/settings.png).

## Verification and Distribution Package

After installing the dependencies, run the price-parsing regression checks from the project root:

```powershell
python -m unittest discover -s tests -v
```

These checks use local fixtures and do not query the airline portal.

To create the ZIP, run:

```powershell
powershell -NoProfile -File scripts\build_submission_zip.ps1
```

The archive is written to `scripts/airprice-software.zip` and is ignored by Git. Generate it when a downloadable package is needed; it is not part of the source tree published to GitHub. It includes source code, tests, documentation, configuration examples, and selected public materials from `data/` and `validation/`. Local settings, credentials, generated data in `DADOS_BRUTOS/`, execution evidence in `LOGS/`, browser profiles, and caches are excluded.

## 🔒 Security

Before publishing or versioning the project, verify that you do not expose:

- Google credential JSON files;
- private spreadsheet IDs;
- `config/config.ini` with real local settings;
- generated spreadsheets under `DADOS_BRUTOS/`, unless publication is intentional;
- screenshots or raw HTML from `LOGS/`, which may contain browsing data;
- proxy lists, passwords, or tokens.

See also [SECURITY.md](SECURITY.md).

## 📄 License

This project is distributed under the **GNU General Public License v3.0 or later** (`GPL-3.0-or-later`). See [LICENSE](LICENSE).
