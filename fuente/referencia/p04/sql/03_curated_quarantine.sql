-- Curated: el Parquet que escribió validate.py (los tipos deben coincidir con los del archivo)
CREATE EXTERNAL TABLE IF NOT EXISTS delab_p04.curated_orders (
  order_id     string,
  customer_id  string,
  product_id   string,
  order_ts     timestamp,
  quantity     int,
  unit_price   decimal(10,2),
  amount       decimal(12,2),
  status       string,
  dq_reason    string
)
STORED AS PARQUET
LOCATION 's3://TU-BUCKET/curated/orders/';

-- Quarantine: una línea JSON por fila apartada (una columna por campo del JSON)
CREATE EXTERNAL TABLE IF NOT EXISTS delab_p04.quarantine_orders (
  run_id       string,
  reason       string,
  source_file  string,
  line_no      int,
  raw_line     string
)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
STORED AS TEXTFILE
LOCATION 's3://TU-BUCKET/quarantine/orders/';

-- Mirada rápida a cada una
SELECT * FROM delab_p04.curated_orders LIMIT 5;
SELECT * FROM delab_p04.quarantine_orders LIMIT 5;
