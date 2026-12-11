# DataCo Supply Chain Analytics — Python & MySQL

An end-to-end supply-chain analytics portfolio project using Python, MySQL, Pandas, SQLAlchemy and Streamlit. It turns the wide DataCo SMART Supply Chain CSV into a relational database, analyses sales and delivery performance with SQL, and presents selected KPIs in an interactive dashboard.

**Status:** source code and documentation are prepared. A complete run requires the external CSV dataset and a local MySQL 8.0+ instance. The dataset is not included in this repository.

## Business questions
- How much revenue and order profit does the business generate?
- How do monthly sales and order volumes change over time?
- Which shipping modes and markets have the highest late-delivery percentages?
- Which products and categories contribute the most sales?
- Which customer segments and countries generate the most revenue?
- How can regions be ranked by revenue within each market using SQL window functions?

## Stack
Python 3.10+, Pandas, NumPy, MySQL 8.0+, SQLAlchemy, PyMySQL, Matplotlib, Streamlit and pytest.

## Project structure
- app.py — Streamlit dashboard
- src/db.py — database connection configuration
- src/transform.py — transforms the wide source CSV into relational tables
- src/load_data.py — loads the transformed data into MySQL
- src/analyze.py — produces CSV reports and PNG charts
- sql/01_schema_mysql.sql — database and table definitions
- sql/02_analysis_queries.sql — business analysis queries
- tests/test_transform.py — unit tests using synthetic data
- docs/PROJECT_WALKTHROUGH.md — project workflow and interview explanation
- data/raw/ — place the source CSV here
- reports/ — generated reports and charts

## Dataset
Download DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS from:
- Kaggle: https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis
- Mendeley Data: https://data.mendeley.com/datasets/8gx2fvg2k6/5

Extract the main file to data/raw/DataCoSupplyChainDataset.csv. The distributed file is commonly encoded as latin1 / ISO-8859-1; the loader uses that encoding.

The dataset contains historical order and fulfillment records, not live warehouse stock snapshots. This project measures product sales velocity from order history; it does not claim to calculate physical on-hand stock or true inventory turnover. Those require inventory snapshots, replenishment events and cost data.

## Setup on Windows
1. Install Python 3.10+, MySQL Server 8.0+ and (recommended) MySQL Workbench.
2. In PowerShell, create and activate a virtual environment:
   - py -m venv .venv
   - .venv\Scripts\Activate.ps1
   - python -m pip install --upgrade pip
   - pip install -r requirements.txt
3. Copy .env.example to .env and fill in DB_USER and DB_PASSWORD. Keep .env private; it is git-ignored.
4. Run sql/01_schema_mysql.sql in MySQL Workbench.
5. Download the dataset and put DataCoSupplyChainDataset.csv into data/raw/.
6. Load the data from the project root: python -m src.load_data
7. To replace previously loaded data: python -m src.load_data --replace
8. Run sql/02_analysis_queries.sql in MySQL Workbench for SQL analysis.
9. Generate charts/reports: python -m src.analyze
10. Launch the dashboard: streamlit run app.py
11. Run tests: python -m pytest -q

You can supply a different CSV path with python -m src.load_data --csv "C:\path\to\DataCoSupplyChainDataset.csv" --replace.

## Python and SQL responsibilities
Python performs ingestion and transformation, ID/date/numeric cleaning, database loading, report generation and dashboard rendering. SQL defines the relational schema and performs joins, aggregations, date analysis, CTEs and window-function analysis. The dashboard consumes query results from MySQL.

## Data model and grain
The original CSV is at order-item grain (one row per product line). This project creates:
- dim_customers — analytical customer attributes only
- dim_departments — department lookup
- dim_products — product and category attributes
- fact_orders — one row per order
- fact_fulfillment — one row per order
- fact_order_items — one row per ordered product line

This prevents multi-item orders being counted as multiple orders. Order profit is stored once in fact_orders; line-level sales are stored in fact_order_items.

## Data-quality choices
- Customer email, password, street and ZIP fields are intentionally not imported.
- IDs are normalized to strings; dates and numeric measures are converted with invalid values represented as missing.
- Orders and fulfillment are deduplicated by Order Id; line items by Order Item Id.
- Profit is summed from the one-row-per-order table to avoid multiplying it by line count.
- This is a historical analytical dataset, not a real-time supply-chain feed.
- No predictive model is claimed in this version. A future risk model should exclude post-delivery information to prevent target leakage.

## Reference and acknowledgement
This is an independently implemented learning project in the same problem domain as the public reference repository https://github.com/naak-ktr/Data-Analysis-on-DataCo-Supply-Chain. The code, schema, transformation pipeline, queries, dashboard and documentation in this repository are newly written. The DataCo dataset is separately credited to its provider above.

## Author
Yash Soni — Data Analytics Portfolio Project