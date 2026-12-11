"""Create CSV reports and charts from MySQL query results."""
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import text
from src.db import ROOT_DIR, get_engine

REPORT_DIR = ROOT_DIR / "reports"
FIGURE_DIR = REPORT_DIR / "figures"
QUERIES = {
 "monthly_sales": """SELECT DATE_FORMAT(o.order_date,'%Y-%m') AS period,SUM(i.sales) AS sales,COUNT(DISTINCT o.order_id) AS orders FROM fact_orders o JOIN fact_order_items i ON i.order_id=o.order_id WHERE o.order_date IS NOT NULL GROUP BY DATE_FORMAT(o.order_date,'%Y-%m') ORDER BY period""",
 "delivery_by_mode": """SELECT shipping_mode,COUNT(*) AS orders,AVG(actual_shipping_days) AS avg_actual_days,100.0*AVG(CASE WHEN delivery_status='Late delivery' THEN 1 ELSE 0 END) AS late_pct FROM fact_fulfillment GROUP BY shipping_mode ORDER BY late_pct DESC""",
 "category_sales": """SELECT p.category_name,SUM(i.sales) AS sales FROM fact_order_items i JOIN dim_products p ON p.product_card_id=i.product_card_id GROUP BY p.category_name ORDER BY sales DESC LIMIT 15""",
}

def main():
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    engine = get_engine()
    with engine.connect() as conn:
        outputs = {name:pd.read_sql(text(query),conn) for name,query in QUERIES.items()}
        kpis = pd.read_sql(text("SELECT COUNT(*) AS total_orders,ROUND(SUM(order_profit_per_order),2) AS total_order_profit FROM fact_orders"),conn)
    outputs["monthly_sales"].to_csv(REPORT_DIR/"monthly_sales.csv",index=False)
    outputs["delivery_by_mode"].to_csv(REPORT_DIR/"delivery_by_shipping_mode.csv",index=False)
    outputs["category_sales"].to_csv(REPORT_DIR/"top_categories_by_sales.csv",index=False)
    kpis.to_csv(REPORT_DIR/"executive_kpis.csv",index=False)
    monthly = outputs["monthly_sales"]
    if not monthly.empty:
        ax=monthly.plot(x="period",y="sales",kind="line",marker="o",legend=False,figsize=(11,5))
        ax.set(title="Monthly Sales",xlabel="Order month",ylabel="Sales")
        ax.tick_params(axis="x",rotation=45); ax.grid(alpha=.25)
        plt.tight_layout(); plt.savefig(FIGURE_DIR/"monthly_sales.png",dpi=160); plt.close()
    shipping = outputs["delivery_by_mode"]
    if not shipping.empty:
        ax=shipping.plot(x="shipping_mode",y="late_pct",kind="bar",legend=False,figsize=(9,5))
        ax.set(title="Late Delivery Percentage by Shipping Mode",xlabel="Shipping mode",ylabel="Late deliveries (%)")
        ax.tick_params(axis="x",rotation=20); ax.grid(axis="y",alpha=.25)
        plt.tight_layout(); plt.savefig(FIGURE_DIR/"late_delivery_by_shipping_mode.png",dpi=160); plt.close()
    categories = outputs["category_sales"]
    if not categories.empty:
        ax=categories.sort_values("sales").plot(x="category_name",y="sales",kind="barh",legend=False,figsize=(10,7))
        ax.set(title="Top Product Categories by Sales",xlabel="Sales",ylabel="Category")
        ax.grid(axis="x",alpha=.25); plt.tight_layout()
        plt.savefig(FIGURE_DIR/"top_categories_by_sales.png",dpi=160); plt.close()
    print(f"Reports saved under {REPORT_DIR}")
    print(kpis.to_string(index=False))

if __name__ == "__main__":
    main()