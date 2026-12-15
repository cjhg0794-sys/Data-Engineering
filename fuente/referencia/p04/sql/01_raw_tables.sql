CREATE DATABASE IF NOT EXISTS delab_p04;

-- Pedidos RAW: todo como TEXTO, tal como llegó. Si una columna trae basura, la carga no se rompe.
-- OpenCSVSerDe lee por POSICIÓN (no por nombre de columna): lo vas a notar en el último archivo.
CREATE EXTERNAL TABLE IF NOT EXISTS delab_p04.raw_orders (
  order_id     string,
  customer_id  string,
  product_id   string,
  order_ts     string,
  quantity     string,
  unit_price   string,
  amount       string,
  status       string
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES ('separatorChar' = ',', 'quoteChar' = '"', 'escapeChar' = '\\')
STORED AS TEXTFILE
LOCATION 's3://TU-BUCKET/raw/orders/'
TBLPROPERTIES ('skip.header.line.count' = '1');

-- Catálogo de productos (Parquet, ya viene con tipos)
CREATE EXTERNAL TABLE IF NOT EXISTS delab_p04.raw_products (
  product_id   string,
  name         string,
  category     string,
  list_price   decimal(10,2)
)
STORED AS PARQUET
LOCATION 's3://TU-BUCKET/raw/products/';

-- Mirada rápida
SELECT * FROM delab_p04.raw_orders LIMIT 5;
