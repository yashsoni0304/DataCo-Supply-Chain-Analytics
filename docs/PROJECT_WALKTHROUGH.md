# Project walkthrough

## Business problem
The project examines sales, order profit and delivery reliability across products, customers, markets and shipping methods using historical supply-chain transaction data.

## Workflow
1. The raw CSV contains one row per order item.
2. Python/Pandas standardizes IDs, dates and numeric columns, removes duplicate dimension records and separates the input into relational DataFrames.
3. MySQL stores customer, department and product dimensions plus order, fulfillment and order-item facts.
4. SQL performs aggregations, joins, date analysis, CTEs and window-function analysis.
5. Python produces CSV reports and Matplotlib charts; Streamlit displays an interactive dashboard from MySQL query results.

## Python responsibilities
- src/transform.py: normalize IDs, parse date/numeric columns, deduplicate at the correct grain and omit customer email/password/street/ZIP fields.
- src/load_data.py: ingest the CSV and load dimensions before dependent fact tables.
- src/analyze.py: retrieve SQL aggregates and save charts/reports.
- app.py: query MySQL and render dashboard charts and KPIs.

## SQL responsibilities
- 01_schema_mysql.sql: create a relational schema with primary/foreign keys.
- 02_analysis_queries.sql: KPIs, monthly sales, shipping-mode performance, market delivery rates, category/product sales, segment performance, country revenue and regional ranking via DENSE_RANK().

## Why grain matters
A single order may contain multiple order items. The model keeps one row per Order Id in fact_orders and fact_fulfillment, and one row per Order Item Id in fact_order_items. Order profit is summed from fact_orders only; sales is aggregated from the line-item table. This prevents repeated order profit from being multiplied by the number of items in an order.

## Important caveat
The dataset contains historical transaction and delivery information, not physical stock snapshots, replenishment events or a complete cost ledger. Product units sold can be treated as a sales-velocity proxy, but not as current inventory or true inventory turnover.

## Interview explanation
"I built a supply-chain analytics workflow using Python and MySQL. The raw DataCo file was at order-item grain, so I used Pandas to clean and normalize it into customer, product, department, order, fulfillment and order-item tables. I created primary and foreign keys in MySQL and used joins, aggregations, CTEs and window functions to analyse revenue, profitability and delivery performance. Python then generated reporting charts and a Streamlit dashboard connected to MySQL. I also controlled for data grain so multi-item orders were not counted as separate orders."

Only use this explanation after running the project and being able to explain the code and decisions yourself.