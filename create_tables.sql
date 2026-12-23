-- ====================================================================
-- Database Schema: Brazilian E-Commerce Public Dataset by Olist
-- Database Name: brazilian_ecommerce
-- Dialect: PostgreSQL
-- ====================================================================
-- --------------------------------------------------------------------
-- 1. Drop existing tables in reverse dependency order
-- --------------------------------------------------------------------
DROP TABLE IF EXISTS order_reviews CASCADE;
DROP TABLE IF EXISTS order_payments CASCADE;
DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS product_category_name_translation CASCADE;
DROP TABLE IF EXISTS sellers CASCADE;
DROP TABLE IF EXISTS geolocation CASCADE;
DROP TABLE IF EXISTS customers CASCADE;
-- --------------------------------------------------------------------
-- 2. Create 'customers' table
-- Source: olist_customers_dataset.csv (99,441 rows)
-- --------------------------------------------------------------------
CREATE TABLE customers (
    customer_id VARCHAR(32) PRIMARY KEY,
    customer_unique_id VARCHAR(32) NOT NULL,
    customer_zip_code_prefix VARCHAR(5) NOT NULL,
    customer_city VARCHAR(100) NOT NULL,
    customer_state VARCHAR(10) NOT NULL,
    customer_state_name VARCHAR(50),
    customer_region VARCHAR(30)
);
COMMENT ON TABLE customers IS 'Customer demographic and location information';
COMMENT ON COLUMN customers.customer_id IS 'Unique identifier per order/customer session';
COMMENT ON COLUMN customers.customer_unique_id IS 'Unique identifier of the physical customer across all orders';
-- --------------------------------------------------------------------
-- 3. Create 'geolocation' table
-- Source: olist_geolocation_dataset.csv (1,000,163 rows)
-- --------------------------------------------------------------------
CREATE TABLE geolocation (
    geolocation_zip_code_prefix VARCHAR(5) NOT NULL,
    geolocation_lat DOUBLE PRECISION NOT NULL,
    geolocation_lng DOUBLE PRECISION NOT NULL,
    geolocation_city VARCHAR(100) NOT NULL,
    geolocation_state VARCHAR(10) NOT NULL
);
CREATE INDEX idx_geolocation_zip ON geolocation(geolocation_zip_code_prefix);
COMMENT ON TABLE geolocation IS 'Brazilian zip codes and geographical coordinates';
-- --------------------------------------------------------------------
-- 4. Create 'sellers' table
-- Source: olist_sellers_dataset.csv (3,095 rows)
-- --------------------------------------------------------------------
CREATE TABLE sellers (
    seller_id VARCHAR(32) PRIMARY KEY,
    seller_zip_code_prefix VARCHAR(5) NOT NULL,
    seller_city VARCHAR(100) NOT NULL,
    seller_state VARCHAR(10) NOT NULL
);
COMMENT ON TABLE sellers IS 'Information about merchants / sellers fulfilled through Olist';
-- --------------------------------------------------------------------
-- 5. Create 'product_category_name_translation' table
-- Source: product_category_name_translation.csv (71 rows)
-- --------------------------------------------------------------------
CREATE TABLE product_category_name_translation (
    product_category_name VARCHAR(100) PRIMARY KEY,
    product_category_name_english VARCHAR(100) NOT NULL
);
COMMENT ON TABLE product_category_name_translation IS 'Translates Portuguese category names to English';
-- --------------------------------------------------------------------
-- 6. Create 'products' table
-- Source: olist_products_dataset.csv (32,951 rows)
-- --------------------------------------------------------------------
CREATE TABLE products (
    product_id VARCHAR(32) PRIMARY KEY,
    product_category_name VARCHAR(100),
    product_name_lenght INTEGER,
    product_description_lenght INTEGER,
    product_photos_qty INTEGER,
    product_weight_g NUMERIC(10, 2),
    product_length_cm NUMERIC(10, 2),
    product_height_cm NUMERIC(10, 2),
    product_width_cm NUMERIC(10, 2)
);
CREATE INDEX idx_products_category ON products(product_category_name);
COMMENT ON TABLE products IS 'Product attributes, physical dimensions, and categories';
-- --------------------------------------------------------------------
-- 7. Create 'orders' table
-- Source: olist_orders_dataset.csv (99,441 rows)
-- --------------------------------------------------------------------
CREATE TABLE orders (
    order_id VARCHAR(32) PRIMARY KEY,
    customer_id VARCHAR(32) NOT NULL REFERENCES customers(customer_id) ON DELETE CASCADE,
    order_status VARCHAR(30) NOT NULL,
    order_purchase_timestamp TIMESTAMP NOT NULL,
    order_approved_at TIMESTAMP,
    order_delivered_carrier_date TIMESTAMP,
    order_delivered_customer_date TIMESTAMP,
    order_estimated_delivery_date TIMESTAMP NOT NULL
);
CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_orders_purchase_timestamp ON orders(order_purchase_timestamp);
CREATE INDEX idx_orders_status ON orders(order_status);
COMMENT ON TABLE orders IS 'Core order lifecycle and timestamp records';
-- --------------------------------------------------------------------
-- 8. Create 'order_items' table
-- Source: olist_order_items_dataset.csv (112,650 rows)
-- --------------------------------------------------------------------
CREATE TABLE order_items (
    order_id VARCHAR(32) NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
    order_item_id INTEGER NOT NULL,
    product_id VARCHAR(32) NOT NULL REFERENCES products(product_id),
    seller_id VARCHAR(32) NOT NULL REFERENCES sellers(seller_id),
    shipping_limit_date TIMESTAMP NOT NULL,
    price NUMERIC(10, 2) NOT NULL,
    freight_value NUMERIC(10, 2) NOT NULL,
    PRIMARY KEY (order_id, order_item_id)
);
CREATE INDEX idx_order_items_product_id ON order_items(product_id);
CREATE INDEX idx_order_items_seller_id ON order_items(seller_id);
COMMENT ON TABLE order_items IS 'Item-level details inside each order including pricing and freight';
-- --------------------------------------------------------------------
-- 9. Create 'order_payments' table
-- Source: olist_order_payments_dataset.csv (103,886 rows)
-- --------------------------------------------------------------------
CREATE TABLE order_payments (
    order_id VARCHAR(32) NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
    payment_sequential INTEGER NOT NULL,
    payment_type VARCHAR(30) NOT NULL,
    payment_installments INTEGER NOT NULL,
    payment_value NUMERIC(10, 2) NOT NULL,
    PRIMARY KEY (order_id, payment_sequential)
);
CREATE INDEX idx_order_payments_order_id ON order_payments(order_id);
COMMENT ON TABLE order_payments IS 'Payment options, installments, and paid transaction amounts';
-- --------------------------------------------------------------------
-- 10. Create 'order_reviews' table
-- Source: olist_order_reviews_dataset.csv (99,224 rows)
-- --------------------------------------------------------------------
CREATE TABLE order_reviews (
    review_id VARCHAR(32) NOT NULL,
    order_id VARCHAR(32) NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
    review_score SMALLINT NOT NULL,
    review_comment_title TEXT,
    review_comment_message TEXT,
    review_creation_date TIMESTAMP NOT NULL,
    review_answer_timestamp TIMESTAMP NOT NULL,
    PRIMARY KEY (review_id, order_id)
);
CREATE INDEX idx_order_reviews_order_id ON order_reviews(order_id);
CREATE INDEX idx_order_reviews_score ON order_reviews(review_score);
COMMENT ON TABLE order_reviews IS 'Customer reviews and feedback ratings for orders';
