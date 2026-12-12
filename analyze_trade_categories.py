"""Analyze the BBS category-level Bangladesh trade dataset."""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


DATA_FILE = Path(__file__).with_name(
    "bangladesh_trade_category_monthly_FY2024-25_FY2025-26.csv"
)
SUMMARY_FILE = Path(__file__).with_name(
    "bangladesh_trade_category_summary.csv"
)
CHART_FILE = Path(__file__).with_name(
    "bangladesh_trade_category_trends.png"
)
MONTHLY_CHART_FILE = Path(__file__).with_name(
    "bangladesh_trade_category_monthly_trends.png"
)


MONTH_ORDER = [
    "July", "August", "September", "October", "November", "December",
    "January", "February", "March", "April", "May", "June",
]


def main():
    df = pd.read_csv(DATA_FILE)
    df["month"] = pd.Categorical(df["month"], categories=MONTH_ORDER, ordered=True)
    df = df.sort_values(["trade_flow", "product_category", "fiscal_year", "month_number"])

    summary = (
        df.groupby(["trade_flow", "product_category", "fiscal_year"], observed=True)
        .agg(
            annual_value_million_bdt=("value_million_bdt", "sum"),
            average_monthly_value_million_bdt=("value_million_bdt", "mean"),
            highest_monthly_value_million_bdt=("value_million_bdt", "max"),
        )
        .reset_index()
    )
    comparison = summary.pivot(
        index=["trade_flow", "product_category"],
        columns="fiscal_year",
        values="annual_value_million_bdt",
    ).reset_index()
    comparison["year_on_year_change_million_bdt"] = (
        comparison["FY2025-26"] - comparison["FY2024-25"]
    )
    comparison["year_on_year_change_percent"] = np.where(
        comparison["FY2024-25"] != 0,
        comparison["year_on_year_change_million_bdt"]
        / comparison["FY2024-25"]
        * 100,
        np.nan,
    )
    comparison = comparison.sort_values(["trade_flow", "product_category"])
    comparison.to_csv(SUMMARY_FILE, index=False, float_format="%.2f")

    print("Annual category totals (million BDT):")
    print(comparison.to_string(index=False, float_format=lambda value: f"{value:,.2f}"))
    print(f"\nSummary saved to: {SUMMARY_FILE}")

    # A compact dashboard-style figure: top export categories and top import categories.
    fig, axes = plt.subplots(2, 1, figsize=(12, 10), constrained_layout=True)
    colors = {"FY2024-25": "#336B87", "FY2025-26": "#A05C43"}
    for axis, flow in zip(axes, ["Export", "Import"]):
        flow_data = comparison[comparison["trade_flow"] == flow].copy()
        flow_data = flow_data.set_index("product_category")[["FY2024-25", "FY2025-26"]]
        flow_data.plot(kind="bar", ax=axis, color=[colors["FY2024-25"], colors["FY2025-26"]])
        axis.set_title(f"Bangladesh {flow.lower()} values by product category")
        axis.set_ylabel("Annual value (million BDT)")
        axis.set_xlabel("")
        axis.grid(axis="y", alpha=0.25)
        axis.legend(title="Fiscal year")
        axis.tick_params(axis="x", rotation=25)

    fig.suptitle("Bangladesh export and import categories: FY2024-25 vs FY2025-26", fontsize=14)
    fig.savefig(CHART_FILE, dpi=200)
    print(f"Chart saved to: {CHART_FILE}")

    # Small multiples preserve the scale of smaller categories such as rice and leather.
    products = df[["trade_flow", "product_category"]].drop_duplicates()
    fig, axes = plt.subplots(3, 4, figsize=(15, 11))
    axes = axes.flatten()
    for axis, (_, product_row) in zip(axes, products.iterrows()):
        product = product_row["product_category"]
        flow = product_row["trade_flow"]
        product_data = df[
            (df["trade_flow"] == flow) & (df["product_category"] == product)
        ]
        for fiscal_year, year_data in product_data.groupby("fiscal_year", observed=True):
            axis.plot(
                year_data["month"].astype(str),
                year_data["value_million_bdt"],
                marker="o",
                linewidth=1.8,
                label=fiscal_year,
            )
        axis.set_title(product, fontsize=10)
        axis.set_ylabel("Million BDT")
        axis.tick_params(axis="x", rotation=45, labelsize=8)
        axis.grid(True, alpha=0.25)
    for axis in axes[len(products):]:
        axis.set_visible(False)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.965),
        ncol=2,
        title="Fiscal year",
    )
    fig.suptitle("Monthly Bangladesh trade category values", fontsize=14, y=0.995)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(MONTHLY_CHART_FILE, dpi=200)
    print(f"Monthly chart saved to: {MONTHLY_CHART_FILE}")


if __name__ == "__main__":
    main()
