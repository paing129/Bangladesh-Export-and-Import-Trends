# Bangladesh Trade Atlas

A dark, interactive dashboard for **Export and Import Trends in Bangladesh (Topic 56)**. Explore 12 selected product categories across FY2024-25 and FY2025-26 with monthly charts, product rankings, heatmaps, indexed comparisons and CSV downloads.

## Academic details

| Field | Details |
|---|---|
| Student | Thay Thay Wong |
| Program | BBA in Accounting, Department of Accounting |
| Institution | Daffodil International University |
| Semester | 5th semester |
| Course | Application of Python in Business |
| Course code | 0613-201 |
| Course teacher | S.K.M Shadekul Islam |

## Run

Use Python 3.13, then run from this directory:

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Explore

- **Overview:** separate export/import totals, monthly pulse, category rankings.
- **Export sectors / Import sectors:** select a ranking bar to inspect monthly movement; clear the selection to return to the full filtered flow.
- **Monthly patterns:** product-by-month heatmap showing each month's share of its selected-period product total.
- **Compare products:** absolute values, indexed trends (first selected month = 100), and matched-period YoY changes.
- **Data & methods:** filtered CSV export, source attribution, calculations and academic details.

Global fiscal year, month window, products and units live in the left sidebar. The right panel reflects the active selection. Plotly charts support hover details, zoom and image download. On narrow screens, columns stack and the sidebar can collapse.

## Data and limitations

288 observations: 12 selected products × 12 months × 2 fiscal years. Values are nominal million BDT; display in billion BDT divides by 1,000. Selected categories are **not national totals** and must not be interpreted as a national trade balance. Partial windows are period totals, not annual totals. Imports increasing is not automatically good or bad; KPI changes use neutral styling.

Source attribution supplied with the dataset: [Bangladesh Bureau of Statistics, Foreign Trade Statistics, June 2026, Tables 5–11](https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-bbs/2026/8/e3463caf-4c49-4455-b15b-f7b3d1301e60.pdf). Transcription and publication/revision status require reconciliation against the source before academic submission. The dashboard describes the supplied data; it does not establish causes or forecast trade.

See [DATA_DICTIONARY.md](DATA_DICTIONARY.md). The original transcription builder and static analysis script are included for reproducibility. The prior academic report is maintained separately; this repository is the redesigned showcase and analysis source.

## Validate

```sh
python test_dashboard.py
python analyze_trade_categories.py
```

The checks cover all six views, known export/import totals, matched months, comparison modes, missing prior-year data, empty selections and reset behavior.

## Deploy on Streamlit Community Cloud

1. Sign in to the secondary GitHub-linked Streamlit workspace, **paing129**.
2. Create an app from `paing129/Bangladesh-Export-and-Import-Trends`.
3. Choose branch `main`, entrypoint `app.py`, Python **3.13** in advanced settings.
4. Deploy. No secrets are required.

Visual concept inspired by the card-based [Streamlit Interactive Dashboard](https://github.com/prathamgarg1603-ml/Streamlit-Interactive-Dashboard); this implementation and trade-specific analysis are independently written.
