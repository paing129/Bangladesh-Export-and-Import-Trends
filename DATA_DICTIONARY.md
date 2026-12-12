# Dataset dictionary

File: `bangladesh_trade_category_monthly_FY2024-25_FY2025-26.csv`

| Column | Meaning |
|---|---|
| `fiscal_year` | Fiscal year label; July through June. |
| `month_number` | Fiscal month number, 1 for July through 12 for June. |
| `month` | Fiscal month name. |
| `trade_flow` | `Export` or `Import`. |
| `product_category` | Selected product series reported by BBS. |
| `value_million_bdt` | Reported value in million Bangladeshi Taka. |
| `unit` | Unit label retained from the source table. |
| `source_table` | BBS table number used for the series. |
| `source_report` | Name and release of the BBS report. |
| `source_url` | Exact official BBS report URL. |
| `data_status` | Provenance note: official reported series. |

## Category coverage

Exports: knitted ready-made garments, non-knitted ready-made garments, raw
hides/skins/leather, and shrimps/prawn.

Imports: machinery/parts, electrical machinery, soya bean, palm oil, rice,
wheat, iron/steel, and plastics/articles.

The dataset has 12 categories × 12 months × 2 fiscal years = 288 rows. It is a
selected-category dataset, not the complete universe of Bangladesh trade.
