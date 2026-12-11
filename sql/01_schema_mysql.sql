-- Run in MySQL Workbench before running the Python loader.
CREATE DATABASE IF NOT EXISTS dataco_supply_chain CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE dataco_supply_chain;

CREATE TABLE IF NOT EXISTS dim_customers (
  customer_id VARCHAR(50) PRIMARY KEY, first_name VARCHAR(100), last_name VARCHAR(100),
  customer_segment VARCHAR(80), city VARCHAR(120), state VARCHAR(120), country VARCHAR(120)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS dim_departments (
  department_id VARCHAR(50) PRIMARY KEY, department_name VARCHAR(150)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS dim_products (
  product_card_id VARCHAR(50) PRIMARY KEY, category_id VARCHAR(50), category_name VARCHAR(150),
  product_name VARCHAR(255), product_price DECIMAL(12,2), product_status TINYINT,
  INDEX idx_products_category (category_name)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS fact_orders (
  order_id VARCHAR(50) PRIMARY KEY, customer_id VARCHAR(50), department_id VARCHAR(50),
  order_date DATE, shipping_date DATE, order_status VARCHAR(80), market VARCHAR(100),
  order_city VARCHAR(120), order_state VARCHAR(120), order_country VARCHAR(120),
  order_region VARCHAR(120), order_profit_per_order DECIMAL(14,2),
  INDEX idx_orders_date (order_date), INDEX idx_orders_region (order_region),
  CONSTRAINT fk_orders_customer FOREIGN KEY (customer_id) REFERENCES dim_customers(customer_id),
  CONSTRAINT fk_orders_department FOREIGN KEY (department_id) REFERENCES dim_departments(department_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS fact_fulfillment (
  order_id VARCHAR(50) PRIMARY KEY, transaction_type VARCHAR(80),
  actual_shipping_days DECIMAL(8,2), scheduled_shipping_days DECIMAL(8,2),
  benefit_per_order DECIMAL(14,2), shipping_mode VARCHAR(80),
  delivery_status VARCHAR(80), late_delivery_risk TINYINT,
  CONSTRAINT fk_fulfillment_order FOREIGN KEY (order_id) REFERENCES fact_orders(order_id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS fact_order_items (
  order_item_id VARCHAR(50) PRIMARY KEY, order_id VARCHAR(50) NOT NULL,
  product_card_id VARCHAR(50), quantity INT, discount_amount DECIMAL(12,2),
  discount_rate DECIMAL(8,4), item_product_price DECIMAL(12,2),
  profit_ratio DECIMAL(10,5), item_total DECIMAL(14,2), sales DECIMAL(14,2),
  INDEX idx_items_order (order_id), INDEX idx_items_product (product_card_id),
  CONSTRAINT fk_items_order FOREIGN KEY (order_id) REFERENCES fact_orders(order_id) ON DELETE CASCADE,
  CONSTRAINT fk_items_product FOREIGN KEY (product_card_id) REFERENCES dim_products(product_card_id)
) ENGINE=InnoDB;

-- Source grain: one row per order item. Orders/fulfillment are deduplicated by Order Id.
-- Customer email, password, street and ZIP attributes are intentionally excluded.