-- Opción A · Athena · preparación (se ejecuta UNA vez, en el editor de Athena, con el workgroup delab-p05).
-- Reemplaza TU-BUCKET en todas las sentencias. Ejecuta UNA sentencia a la vez.

CREATE DATABASE IF NOT EXISTS delab_p05;

-- ---------------------------------------------------------------- curated: tablas externas sobre el Parquet que dejó quality.py
-- Proyección de particiones: Athena deduce las carpetas dt=AAAA-MM-DD sin necesidad de MSCK REPAIR cada día.
CREATE EXTERNAL TABLE IF NOT EXISTS delab_p05.cur_orders (
  order_id string, customer_id string, product_id string,
  quantity bigint, unit_price_cents bigint,
  order_ts string, order_date string, status string
)
PARTITIONED BY (dt string)
STORED AS PARQUET
LOCATION 's3://TU-BUCKET/curated/orders/'
TBLPROPERTIES (
  'projection.enabled' = 'true',
  'projection.dt.type' = 'date',
  'projection.dt.format' = 'yyyy-MM-dd',
  'projection.dt.range' = '2024-01-01,NOW',
  'storage.location.template' = 's3://TU-BUCKET/curated/orders/dt=${dt}/'
);

CREATE EXTERNAL TABLE IF NOT EXISTS delab_p05.cur_customers (
  customer_id string, name string, email_hash string, country string, signup_date string
)
PARTITIONED BY (dt string)
STORED AS PARQUET
LOCATION 's3://TU-BUCKET/curated/customers/'
TBLPROPERTIES (
  'projection.enabled' = 'true',
  'projection.dt.type' = 'date',
  'projection.dt.format' = 'yyyy-MM-dd',
  'projection.dt.range' = '2024-01-01,NOW',
  'storage.location.template' = 's3://TU-BUCKET/curated/customers/dt=${dt}/'
);

CREATE EXTERNAL TABLE IF NOT EXISTS delab_p05.cur_products (
  product_id string, name string, category string, list_price_cents bigint
)
STORED AS PARQUET
LOCATION 's3://TU-BUCKET/curated/products/';

-- ---------------------------------------------------------------- tablas Iceberg: permiten DELETE, INSERT y MERGE por día
CREATE TABLE IF NOT EXISTS delab_p05.fact_orders (
  order_id string, customer_id string, product_id string,
  quantity bigint, unit_price_cents bigint, revenue_cents bigint,
  status string, order_date date
)
PARTITIONED BY (day(order_date))
LOCATION 's3://TU-BUCKET/iceberg/fact_orders/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet', 'write_compression' = 'zstd');

CREATE TABLE IF NOT EXISTS delab_p05.dim_customer (
  customer_id string, name string, email_hash string, country string, signup_date date
)
LOCATION 's3://TU-BUCKET/iceberg/dim_customer/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet', 'write_compression' = 'zstd');

CREATE TABLE IF NOT EXISTS delab_p05.mart_daily_sales (
  order_date date, category string, country string,
  orders bigint, units bigint, revenue_cents bigint,
  refunded_orders bigint, cancelled_orders bigint
)
PARTITIONED BY (day(order_date))
LOCATION 's3://TU-BUCKET/iceberg/mart_daily_sales/'
TBLPROPERTIES ('table_type' = 'ICEBERG', 'format' = 'parquet', 'write_compression' = 'zstd');

-- el catálogo de productos se reemplaza completo cada día: una vista basta
CREATE OR REPLACE VIEW delab_p05.dim_product AS
SELECT product_id, name, category, list_price_cents FROM delab_p05.cur_products;
