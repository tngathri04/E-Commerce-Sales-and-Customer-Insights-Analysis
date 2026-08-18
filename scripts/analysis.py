"""
E-Commerce Sales and Customer Insights Analysis
================================================

Standalone Python script version of the analysis (see
notebooks/ecommerce_analysis.ipynb for the same workflow with
inline explanations).

What this script does, end to end:
    1. Load the raw dataset
    2. Clean it (missing values, duplicates)
    3. Engineer Revenue / Month columns
    4. Compute core KPIs
    5. Break revenue down by category, region, product, customer, month
    6. Save charts to visualizations/
    7. Export the cleaned dataset (used by the SQL analysis)
    8. Export dashboard_data.json (used by dashboard.html)
    9. Print a plain-text summary report to the console

Usage:
    python scripts/analysis.py
    python scripts/analysis.py --data ../data/ecommerce_sales.csv --outdir ..
"""

import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")  # safe for headless / no-display environments
import matplotlib.pyplot as plt
import pandas as pd


MONTH_ORDER = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

CHART_COLORS = {
    "category": "#2E86AB",
    "monthly": "#A23B72",
    "products": "#F18F01",
    "region": "#C73E1D",
    "customers": "#3B1F2B",
}


def load_data(path: str) -> pd.DataFrame:
    """Load the raw CSV dataset."""
    df = pd.read_csv(path)
    print(f"Loaded {len(df):,} rows from {path}")
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Report on and remove missing values and duplicate rows."""
    missing = df.isnull().sum()
    dupes = df.duplicated().sum()

    print("\nMissing values before cleaning:")
    print(missing[missing > 0] if missing.any() else "  none")
    print(f"Duplicate rows before cleaning: {dupes}")

    df = df.dropna().drop_duplicates()

    print(f"\nShape after cleaning: {df.shape}")
    return df


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add Revenue, Month, and Month_Name columns."""
    df = df.copy()
    df["Revenue"] = df["Quantity"] * df["Price"]
    df["Date"] = pd.to_datetime(df["Date"])
    df["Month"] = df["Date"].dt.month
    df["Month_Name"] = df["Date"].dt.strftime("%b")
    return df


def compute_kpis(df: pd.DataFrame) -> dict:
    """Compute headline business metrics."""
    total_revenue = float(df["Revenue"].sum())
    total_orders = int(df["Order ID"].nunique())
    total_customers = int(df["Customer ID"].nunique())
    avg_order_value = total_revenue / total_orders

    kpis = {
        "total_revenue": round(total_revenue, 2),
        "total_orders": total_orders,
        "total_customers": total_customers,
        "avg_order_value": round(avg_order_value, 2),
    }

    print("\n--- Key Metrics ---")
    print(f"Total Revenue:    Rs. {kpis['total_revenue']:,.2f}")
    print(f"Total Orders:     {kpis['total_orders']:,}")
    print(f"Total Customers:  {kpis['total_customers']:,}")
    print(f"Avg Order Value:  Rs. {kpis['avg_order_value']:,.2f}")
    return kpis


def breakdown(df: pd.DataFrame, column: str, top_n: int = None) -> pd.Series:
    """Generic groupby-sum-sort helper used for every breakdown."""
    series = df.groupby(column)["Revenue"].sum().sort_values(ascending=False)
    return series.head(top_n) if top_n else series


def monthly_trend(df: pd.DataFrame) -> pd.Series:
    """Revenue grouped by calendar month, in Jan-Dec order."""
    return df.groupby("Month_Name")["Revenue"].sum().reindex(MONTH_ORDER)


def save_bar_chart(series: pd.Series, title: str, xlabel: str, ylabel: str,
                    out_path: str, color: str, horizontal: bool = False):
    plt.figure(figsize=(9, 5.5) if not horizontal else (9, 6))
    if horizontal:
        series.sort_values().plot(kind="barh", color=color)
    else:
        series.plot(kind="bar", color=color)
        plt.xticks(rotation=30, ha="right")
    plt.title(title, fontsize=14, fontweight="bold")
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()
    print(f"Saved chart: {out_path}")


def save_line_chart(series: pd.Series, title: str, xlabel: str, ylabel: str,
                     out_path: str, color: str):
    plt.figure(figsize=(10, 5.5))
    series.plot(kind="line", marker="o", color=color, linewidth=2)
    plt.title(title, fontsize=14, fontweight="bold")
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()
    print(f"Saved chart: {out_path}")


def print_findings(category_sales, region_sales, product_sales, monthly_sales):
    top_category = category_sales.index[0]
    top_region = region_sales.index[0]
    top_product = product_sales.index[0]
    best_month = monthly_sales.idxmax()
    worst_month = monthly_sales.idxmin()

    print("\n--- Key Findings ---")
    print(f"1. '{top_category}' is the top-performing category by revenue.")
    print(f"2. '{top_region}' is the top-performing region by revenue.")
    print(f"3. '{top_product}' is the single highest-revenue product.")
    print(f"4. Revenue peaked in {best_month} and was lowest in {worst_month}.")
    print("5. A small group of repeat customers drives a large share of revenue "
          "(see the top-10 customers breakdown).")


def main():
    parser = argparse.ArgumentParser(description="E-commerce sales analysis")
    parser.add_argument("--data", default="../data/ecommerce_sales.csv",
                         help="Path to the raw CSV dataset")
    parser.add_argument("--outdir", default="..",
                         help="Project root (used to locate data/ and visualizations/)")
    args = parser.parse_args()

    viz_dir = os.path.join(args.outdir, "visualizations")
    data_dir = os.path.join(args.outdir, "data")
    os.makedirs(viz_dir, exist_ok=True)
    os.makedirs(data_dir, exist_ok=True)

    # 1-3: load, clean, engineer
    df = load_data(args.data)
    df = clean_data(df)
    df = engineer_features(df)

    # 4: KPIs
    kpis = compute_kpis(df)

    # 5: breakdowns
    category_sales = breakdown(df, "Category")
    region_sales = breakdown(df, "Region")
    product_sales = breakdown(df, "Product", top_n=10)
    customer_sales = breakdown(df, "Customer ID", top_n=10)
    monthly_sales = monthly_trend(df)

    # 6: charts
    save_bar_chart(category_sales, "Revenue by Category", "Category", "Revenue (Rs.)",
                    os.path.join(viz_dir, "category_sales.png"), CHART_COLORS["category"])
    save_line_chart(monthly_sales, "Monthly Revenue Trend (2025)", "Month", "Revenue (Rs.)",
                     os.path.join(viz_dir, "monthly_sales.png"), CHART_COLORS["monthly"])
    save_bar_chart(product_sales, "Top 10 Products by Revenue", "Revenue (Rs.)", "Product",
                    os.path.join(viz_dir, "top_products.png"), CHART_COLORS["products"], horizontal=True)
    save_bar_chart(region_sales, "Revenue by Region", "Region", "Revenue (Rs.)",
                    os.path.join(viz_dir, "region_sales.png"), CHART_COLORS["region"])
    save_bar_chart(customer_sales, "Top 10 Customers by Spend", "Revenue (Rs.)", "Customer ID",
                    os.path.join(viz_dir, "top_customers.png"), CHART_COLORS["customers"], horizontal=True)

    # 7: cleaned dataset export (used by SQL)
    cleaned_path = os.path.join(data_dir, "ecommerce_sales_cleaned.csv")
    df.to_csv(cleaned_path, index=False)
    print(f"\nExported cleaned dataset: {cleaned_path}")

    # 8: dashboard data export (used by dashboard.html)
    dashboard_data = {
        "kpis": kpis,
        "category_sales": [{"label": k, "value": round(v, 2)} for k, v in category_sales.items()],
        "region_sales": [{"label": k, "value": round(v, 2)} for k, v in region_sales.items()],
        "top_products": [{"label": k, "value": round(v, 2)} for k, v in product_sales.items()],
        "top_customers": [{"label": k, "value": round(v, 2)} for k, v in customer_sales.items()],
        "monthly_sales": [{"label": k, "value": round(float(v), 2)} for k, v in monthly_sales.items()],
    }
    dashboard_data_path = os.path.join(args.outdir, "dashboard_data.json")
    with open(dashboard_data_path, "w") as f:
        json.dump(dashboard_data, f, indent=2)
    print(f"Exported dashboard data: {dashboard_data_path}")

    # 9: findings
    print_findings(category_sales, region_sales, product_sales, monthly_sales)


if __name__ == "__main__":
    main()
