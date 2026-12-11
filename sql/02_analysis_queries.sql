USE dataco_supply_chain;

-- 1. Executive KPIs. Aggregate each grain separately to avoid multiplying order profit.
WITH order_kpis AS (
  SELECT COUNT(*) AS total_orders, COUNT(DISTINCT customer_id) AS unique_customers,
         SUM(order_profit_per_order) AS total_order_profit
  FROM fact_orders
),
sales_kpis AS (SELECT SUM(sales) AS total_sales FROM fact_order_items),
delivery_kpis AS (
  SELECT AVG(actual_shipping_days) AS avg_actual_shipping_days,
         100.0 * AVG(CASE WHEN delivery_status='Late delivery' THEN 1 ELSE 0 END) AS late_delivery_pct
  FROM fact_fulfillment
)
SELECT o.total_orders, o.unique_customers, ROUND(s.total_sales,2) AS total_sales,
       ROUND(o.total_order_profit,2) AS total_order_profit,
       ROUND(d.avg_actual_shipping_days,2) AS avg_actual_shipping_days,
       ROUND(d.late_delivery_pct,2) AS late_delivery_pct
FROM order_kpis o CROSS JOIN sales_kpis s CROSS JOIN delivery_kpis d;

-- 2. Monthly sales and distinct orders.
SELECT DATE_FORMAT(o.order_date,'%Y-%m') AS order_month,
       ROUND(SUM(i.sales),2) AS monthly_sales, COUNT(DISTINCT o.order_id) AS order_count
FROM fact_orders o JOIN fact_order_items i ON i.order_id=o.order_id
WHERE o.order_date IS NOT NULL
GROUP BY DATE_FORMAT(o.order_date,'%Y-%m') ORDER BY order_month;

-- 3. Delivery performance by shipping mode (one fulfillment row per order).
SELECT shipping_mode, COUNT(*) AS order_count,
       ROUND(AVG(actual_shipping_days),2) AS avg_actual_days,
       ROUND(AVG(scheduled_shipping_days),2) AS avg_scheduled_days,
       ROUND(100.0*AVG(CASE WHEN delivery_status='Late delivery' THEN 1 ELSE 0 END),2) AS late_delivery_pct
FROM fact_fulfillment GROUP BY shipping_mode ORDER BY late_delivery_pct DESC;

-- 4. Late-delivery percentage by market.
SELECT o.market, COUNT(*) AS order_count,
       SUM(CASE WHEN f.delivery_status='Late delivery' THEN 1 ELSE 0 END) AS late_orders,
       ROUND(100.0*AVG(CASE WHEN f.delivery_status='Late delivery' THEN 1 ELSE 0 END),2) AS late_delivery_pct
FROM fact_orders o JOIN fact_fulfillment f ON f.order_id=o.order_id
GROUP BY o.market ORDER BY late_delivery_pct DESC;

-- 5. Sales by category.
SELECT p.category_name, ROUND(SUM(i.sales),2) AS total_sales,
       ROUND(SUM(i.item_total),2) AS total_item_value, SUM(i.quantity) AS units_sold,
       COUNT(DISTINCT i.order_id) AS orders
FROM fact_order_items i JOIN dim_products p ON p.product_card_id=i.product_card_id
GROUP BY p.category_name ORDER BY total_sales DESC;

-- 6. Top products by revenue.
SELECT p.product_name, p.category_name, SUM(i.quantity) AS units_sold,
       ROUND(SUM(i.sales),2) AS revenue
FROM fact_order_items i JOIN dim_products p ON p.product_card_id=i.product_card_id
GROUP BY p.product_card_id,p.product_name,p.category_name ORDER BY revenue DESC LIMIT 10;

-- 7. Revenue by customer segment.
SELECT c.customer_segment, COUNT(DISTINCT o.order_id) AS orders,
       COUNT(DISTINCT c.customer_id) AS customers, ROUND(SUM(i.sales),2) AS revenue
FROM dim_customers c JOIN fact_orders o ON o.customer_id=c.customer_id
JOIN fact_order_items i ON i.order_id=o.order_id
GROUP BY c.customer_segment ORDER BY revenue DESC;

-- 8. Top countries by sales.
SELECT o.order_country, COUNT(DISTINCT o.order_id) AS orders, ROUND(SUM(i.sales),2) AS revenue
FROM fact_orders o JOIN fact_order_items i ON i.order_id=o.order_id
GROUP BY o.order_country ORDER BY revenue DESC LIMIT 10;

-- 9. Window function: rank regions by revenue within each market.
WITH region_sales AS (
  SELECT o.market,o.order_region,SUM(i.sales) AS revenue
  FROM fact_orders o JOIN fact_order_items i ON i.order_id=o.order_id
  GROUP BY o.market,o.order_region
)
SELECT market,order_region,ROUND(revenue,2) AS revenue,
       DENSE_RANK() OVER (PARTITION BY market ORDER BY revenue DESC) AS revenue_rank
FROM region_sales ORDER BY market,revenue_rank;

-- 10. Order-based product sales-velocity proxy, not physical inventory turnover.
SELECT p.category_name,p.product_name,SUM(i.quantity) AS units_sold,
       COUNT(DISTINCT i.order_id) AS orders_with_product
FROM fact_order_items i JOIN dim_products p ON p.product_card_id=i.product_card_id
GROUP BY p.product_card_id,p.category_name,p.product_name
ORDER BY units_sold DESC LIMIT 20;