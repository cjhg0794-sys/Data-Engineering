-- Opción B · Snowflake · carga diaria. La corre transform_snowflake.py reemplazando {DT} por el día (AAAA-MM-DD).
-- Cada sentencia termina en «;». Es idempotente: borrar el día y volver a insertarlo deja el mismo resultado.
USE WAREHOUSE DELAB_P05_WH;
USE SCHEMA DELAB_P05.CURATED;

-- 1 · hechos del día: se lee directo del stage (ELT: el dato ya está en S3, Snowflake lo transforma)
DELETE FROM FACT_ORDERS WHERE order_date = '{DT}';

INSERT INTO FACT_ORDERS
SELECT $1:order_id::STRING, $1:customer_id::STRING, $1:product_id::STRING,
       $1:quantity::NUMBER, $1:unit_price_cents::NUMBER,
       $1:quantity::NUMBER * $1:unit_price_cents::NUMBER,
       $1:status::STRING, TO_DATE($1:order_date::STRING)
FROM @STG_CURATED/orders/dt={DT}/;

-- 2 · clientes (upsert)
MERGE INTO DIM_CUSTOMER t
USING (SELECT $1:customer_id::STRING AS customer_id, $1:name::STRING AS name, $1:email_hash::STRING AS email_hash,
              $1:country::STRING AS country, TO_DATE($1:signup_date::STRING) AS signup_date
       FROM @STG_CURATED/customers/dt={DT}/) s
ON t.customer_id = s.customer_id
WHEN MATCHED THEN UPDATE SET name = s.name, email_hash = s.email_hash, country = s.country, signup_date = s.signup_date
WHEN NOT MATCHED THEN INSERT (customer_id, name, email_hash, country, signup_date)
  VALUES (s.customer_id, s.name, s.email_hash, s.country, s.signup_date);

-- 3 · productos: se reemplaza el catálogo completo de una vez
INSERT OVERWRITE INTO DIM_PRODUCT
SELECT $1:product_id::STRING, $1:name::STRING, $1:category::STRING, $1:list_price_cents::NUMBER
FROM @STG_CURATED/products/;

-- 4 · mart del día
DELETE FROM DELAB_P05.MART.DAILY_SALES WHERE order_date = '{DT}';

INSERT INTO DELAB_P05.MART.DAILY_SALES
SELECT f.order_date, COALESCE(p.category, 'desconocido'), COALESCE(c.country, 'desconocido'),
       COUNT(*) AS orders,
       SUM(IFF(f.status IN ('paid', 'shipped'), f.quantity, 0)) AS units,
       SUM(IFF(f.status IN ('paid', 'shipped'), f.revenue_cents, 0)) AS revenue_cents,
       COUNT_IF(f.status = 'refunded') AS refunded_orders,
       COUNT_IF(f.status = 'cancelled') AS cancelled_orders
FROM FACT_ORDERS f
LEFT JOIN DIM_PRODUCT p ON f.product_id = p.product_id
LEFT JOIN DIM_CUSTOMER c ON f.customer_id = c.customer_id
WHERE f.order_date = '{DT}'
GROUP BY f.order_date, COALESCE(p.category, 'desconocido'), COALESCE(c.country, 'desconocido');
