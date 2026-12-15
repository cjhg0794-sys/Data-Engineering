-- Opción A · Athena · carga diaria. La corre transform_athena.py reemplazando {DT} por el día (AAAA-MM-DD).
-- Cada sentencia termina en «;». Es idempotente: borrar el día y volver a insertarlo deja el mismo resultado.

-- 1 · hechos del día (DELETE + INSERT: correrlo dos veces no duplica)
DELETE FROM delab_p05.fact_orders WHERE order_date = DATE '{DT}';

INSERT INTO delab_p05.fact_orders
SELECT order_id, customer_id, product_id, quantity, unit_price_cents,
       quantity * unit_price_cents AS revenue_cents,
       status, CAST(order_date AS date)
FROM delab_p05.cur_orders
WHERE dt = '{DT}';

-- 2 · clientes (upsert: actualiza los que ya existen e inserta los nuevos)
MERGE INTO delab_p05.dim_customer t
USING (SELECT customer_id, name, email_hash, country, CAST(signup_date AS date) AS signup_date
       FROM delab_p05.cur_customers WHERE dt = '{DT}') s
ON t.customer_id = s.customer_id
WHEN MATCHED THEN UPDATE SET name = s.name, email_hash = s.email_hash, country = s.country, signup_date = s.signup_date
WHEN NOT MATCHED THEN INSERT (customer_id, name, email_hash, country, signup_date)
  VALUES (s.customer_id, s.name, s.email_hash, s.country, s.signup_date);

-- 3 · mart del día
DELETE FROM delab_p05.mart_daily_sales WHERE order_date = DATE '{DT}';

INSERT INTO delab_p05.mart_daily_sales
SELECT f.order_date, coalesce(p.category, 'desconocido'), coalesce(c.country, 'desconocido'),
       count(*) AS orders,
       sum(CASE WHEN f.status IN ('paid', 'shipped') THEN f.quantity ELSE 0 END) AS units,
       sum(CASE WHEN f.status IN ('paid', 'shipped') THEN f.revenue_cents ELSE 0 END) AS revenue_cents,
       count_if(f.status = 'refunded') AS refunded_orders,
       count_if(f.status = 'cancelled') AS cancelled_orders
FROM delab_p05.fact_orders f
LEFT JOIN delab_p05.dim_product p ON f.product_id = p.product_id
LEFT JOIN delab_p05.dim_customer c ON f.customer_id = c.customer_id
WHERE f.order_date = DATE '{DT}'
GROUP BY f.order_date, coalesce(p.category, 'desconocido'), coalesce(c.country, 'desconocido');
