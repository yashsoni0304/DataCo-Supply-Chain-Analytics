"""Interactive Streamlit dashboard for DataCo supply chain analytics."""
import pandas as pd
import streamlit as st
from sqlalchemy import text
from src.db import get_engine

st.set_page_config(page_title="DataCo Supply Chain Analytics",page_icon="📦",layout="wide")
st.title("DataCo Supply Chain Analytics")
st.caption("Python + MySQL | Sales, profitability and delivery performance")

@st.cache_data(ttl=300)
def fetch(query):
    with get_engine().connect() as conn:
        return pd.read_sql(text(query),conn)

try:
    kpi=fetch("""SELECT COUNT(*) AS total_orders,COUNT(DISTINCT customer_id) AS customers,ROUND(SUM(order_profit_per_order),2) AS total_profit,ROUND(AVG(order_profit_per_order),2) AS avg_profit FROM fact_orders""")
    sales=fetch("""SELECT DATE_FORMAT(o.order_date,'%Y-%m') AS month,SUM(i.sales) AS sales FROM fact_orders o JOIN fact_order_items i ON i.order_id=o.order_id WHERE o.order_date IS NOT NULL GROUP BY DATE_FORMAT(o.order_date,'%Y-%m') ORDER BY month""")
    delivery=fetch("""SELECT shipping_mode,COUNT(*) AS orders,ROUND(100.0*AVG(CASE WHEN delivery_status='Late delivery' THEN 1 ELSE 0 END),2) AS late_pct FROM fact_fulfillment GROUP BY shipping_mode ORDER BY late_pct DESC""")
    categories=fetch("""SELECT p.category_name,SUM(i.sales) AS sales FROM fact_order_items i JOIN dim_products p ON p.product_card_id=i.product_card_id GROUP BY p.category_name ORDER BY sales DESC LIMIT 12""")
    markets=fetch("""SELECT o.market,COUNT(*) AS orders,ROUND(100.0*AVG(CASE WHEN f.delivery_status='Late delivery' THEN 1 ELSE 0 END),2) AS late_pct FROM fact_orders o JOIN fact_fulfillment f ON f.order_id=o.order_id GROUP BY o.market ORDER BY late_pct DESC""")
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Orders",f"{int(kpi.loc[0,'total_orders']):,}")
    c2.metric("Customers",f"{int(kpi.loc[0,'customers']):,}")
    c3.metric("Order profit",f"{kpi.loc[0,'total_profit']:,.2f}")
    c4.metric("Average profit / order",f"{kpi.loc[0,'avg_profit']:,.2f}")
    left,right=st.columns(2)
    with left:
        st.subheader("Monthly sales"); st.line_chart(sales.set_index("month")["sales"])
    with right:
        st.subheader("Late delivery by shipping mode (%)"); st.bar_chart(delivery.set_index("shipping_mode")["late_pct"])
    left,right=st.columns(2)
    with left:
        st.subheader("Top product categories"); st.bar_chart(categories.set_index("category_name")["sales"])
    with right:
        st.subheader("Late delivery by market (%)"); st.bar_chart(markets.set_index("market")["late_pct"])
    st.subheader("Delivery mode detail")
    st.dataframe(delivery,use_container_width=True,hide_index=True)
    st.caption("Historical order and fulfillment data only; this is not a live inventory snapshot.")
except Exception as exc:
    st.error("The dashboard could not connect to the database or load its tables.")
    st.code(str(exc))
    st.info("Check your .env settings, run sql/01_schema_mysql.sql, then load the CSV with python -m src.load_data.")