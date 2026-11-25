# Dataset: scheduled collection, May 8-15, 2026

`flight_data_may2026.xlsx`: 7,745 recorded queries (17 columns); 6,758 with price (`preco_brl`) and 987 without a recorded price.
Profile column: `modo_privacidade`. Advance window = `dias_antecedencia` + 1 (7/15/30/90 days).

The preprocessing note supplied with the dataset reports removal of seven queries that crossed midnight and one implausible fare (R$ 84.00). The original removal log is not included, so these earlier preprocessing operations cannot be independently repeated from the supplied workbook.

This workbook is a historical study artifact. Changes to the current collector do not recalculate its recorded fares or establish equivalence with the May 2026 source snapshot.

The GitHub repository also retains `data/analise.xlsx` as a legacy priced-only export. It differs from the current workbook and is preserved for provenance. The analysis scripts use `flight_data_may2026.xlsx`; the legacy export is not included in the generated distribution ZIP.

The diagrams and GUI screenshots in this directory are historical or conceptual illustrations. The conceptual `sequence_diagram.png` and detailed `sequence-diagram-full.pdf` are different diagrams. See the technical documentation for current class names, browser navigation, and cleanup behavior.

## Figures and analyses

Run from the project root:

```powershell
pip install -r scripts\requirements.txt
python scripts\fig4_profile_hour.py
python scripts\fig5_route_window.py
```

Both scripts use `data/flight_data_may2026.xlsx` by default and accept an alternative workbook path as their first argument. They use the 6,758 rows with a recorded price; missing-price rows are excluded from the price analyses. Outputs are written to the process working directory:

| Script | Analysis | Output |
|---|---|---|
| `fig4_profile_hour.py` | Mean fare by collection hour/profile; profile medians and Kruskal-Wallis test; KS D statistic for standardized prices against the normal distribution. | `grafico_hora_privacidade_id_print.pdf` |
| `fig5_route_window.py` | Mean fare by route/window; window medians and Kruskal-Wallis test; `H/(n-1)`; Dunn pairwise comparisons with tie and Bonferroni corrections. | `grafico_decaimento_antecedencia.pdf` |

The KS output is a D statistic, not a reported p-value or a calibrated normality decision. The figure titles display the p-value calculated for the selected input. If numerical underflow returns zero for a very small p-value, the output reports `p < 0.001` instead of an exact zero. The calculation methods and output filenames are retained from the supplied figure scripts; the input workbook is not modified.

## Columns

Column names and categorical values are in Portuguese, as written by the tool.

| Column | Meaning |
|---|---|
| `id_coleta` | record identifier |
| `data_hora_local` | collection timestamp (machine clock, UTC−5; no time-zone field) |
| `janela_horario` | time-of-day label (manha = morning, tarde = afternoon, noite = evening, madrugada = night) |
| `plataforma` | portal (LATAM) |
| `url_consultada` | queried URL |
| `origem`, `destino` | origin and destination (IATA) |
| `data_voo` | flight date |
| `dias_antecedencia` | days ahead (window − 1) |
| `preco_brl` | lowest fare in BRL; empty when the query ended without price |
| `hora_saida`, `hora_chegada` | departure and arrival of the lowest fare |
| `modo_privacidade` | browsing profile: "Sem cookies (perfil limpo)" = Clean, "Normal (com cookies)" = Normal, "Incognito" |
| `user_agent_label` | user-agent label |
| `captcha_detectado` | CAPTCHA flag (always False) |
| `dia_semana_busca` | weekday of the collection |
| `experimento_id` | run identifier (scheduler cycle, window, attempt) |
