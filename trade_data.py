"""Pure calculations shared by the dashboard and its checks."""
from pathlib import Path
import pandas as pd

DATA_FILE = Path(__file__).with_name("bangladesh_trade_category_monthly_FY2024-25_FY2025-26.csv")
MONTHS = ["July", "August", "September", "October", "November", "December",
          "January", "February", "March", "April", "May", "June"]
YEARS = ["FY2024-25", "FY2025-26"]
COLORS = {"Export": "#39D9BE", "Import": "#F4B860"}
SHORT = {"Readymade garments (knitted)": "Knitted garments",
         "Readymade garments (not knitted)": "Woven garments",
         "Raw hides, skins and leather": "Hides & leather",
         "Shrimps and prawn": "Shrimps & prawn", "Machinery and parts": "Machinery & parts",
         "Plastics and articles": "Plastics", "Electrical machinery": "Electrical machinery",
         "Iron and steel": "Iron & steel"}

def load_data():
    data = pd.read_csv(DATA_FILE)
    keys = ["fiscal_year", "month_number", "trade_flow", "product_category"]
    if data.duplicated(keys).any() or data.value_million_bdt.isna().any():
        raise ValueError("Duplicate or missing trade observations; review the source CSV.")
    if (data.value_million_bdt < 0).any():
        raise ValueError("Trade values must be nonnegative.")
    data["label"] = data.product_category.map(SHORT).fillna(data.product_category)
    return data.sort_values(keys)

def select_data(data, year, months, categories):
    return data[(data.fiscal_year == year) & data.month_number.between(*months)
                & data.product_category.isin(categories)].copy()

def change(current, prior):
    return None if prior == 0 else (current / prior - 1) * 100

def category_comparison(current, prior):
    keys = ["trade_flow", "product_category", "label"]
    left = current.groupby(keys).value_million_bdt.sum().rename("current")
    right = prior.groupby(keys).value_million_bdt.sum().rename("prior")
    out = pd.concat([left, right], axis=1).reset_index()
    out["change_pct"] = (out.current / out.prior.where(out.prior != 0) - 1) * 100
    return out.sort_values("current", ascending=False)
