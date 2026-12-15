-- Perfilado de raw_orders con SQL (solución de referencia).

-- P1 · filas por archivo
SELECT regexp_extract("$path", '[^/]+$') AS archivo, count(*) AS filas
FROM delab_p04.raw_orders
GROUP BY 1
ORDER BY 1;

-- P2 · la llave: ¿cuántos order_id se repiten?
SELECT count(*)                          AS filas,
       count(DISTINCT order_id)          AS ids_distintos,
       count(*) - count(DISTINCT order_id) AS repetidos
FROM delab_p04.raw_orders;

-- P3 · vacíos en las llaves
SELECT count_if(nullif(trim(customer_id), '') IS NULL) AS sin_cliente,
       count_if(nullif(trim(product_id), '') IS NULL)  AS sin_producto
FROM delab_p04.raw_orders;

-- P4 · tipos por archivo (el último archivo tiene una columna extra en medio: todo se corre una posición)
SELECT regexp_extract("$path", '[^/]+$')                        AS archivo,
       count_if(TRY_CAST(quantity AS integer) IS NULL)          AS cantidad_no_entera,
       count_if(TRY_CAST(amount AS decimal(12,2)) IS NULL)      AS importe_no_numerico
FROM delab_p04.raw_orders
GROUP BY 1
ORDER BY 1;

-- P5 · fechas
SELECT count_if(try(date_parse(order_ts, '%Y-%m-%dT%H:%i:%s')) IS NOT NULL)                     AS formato_iso,
       count_if(try(date_parse(order_ts, '%Y-%m-%dT%H:%i:%s')) IS NULL
            AND try(date_parse(order_ts, '%d/%m/%Y %H:%i')) IS NOT NULL)                         AS formato_proveedor,
       count_if(try(date_parse(order_ts, '%Y-%m-%dT%H:%i:%s')) IS NULL
            AND try(date_parse(order_ts, '%d/%m/%Y %H:%i')) IS NULL)                             AS ilegibles
FROM delab_p04.raw_orders;

-- P6 · rango de fechas legibles
WITH t AS (
  SELECT try(date_parse(order_ts, '%Y-%m-%dT%H:%i:%s')) AS ts FROM delab_p04.raw_orders
)
SELECT min(ts) AS primera,
       max(ts) AS ultima,
       count_if(ts < TIMESTAMP '2024-01-01 00:00:00' OR ts >= TIMESTAMP '2024-02-01 00:00:00') AS fuera_de_enero
FROM t;

-- P7 · valores distintos del estado
SELECT status, count(*) AS filas
FROM delab_p04.raw_orders
GROUP BY 1
ORDER BY 2 DESC
LIMIT 15;

-- P7b · lo mismo, sin el archivo con columnas corridas
SELECT status, count(*) AS filas
FROM delab_p04.raw_orders
WHERE "$path" NOT LIKE '%orders_part_05%'
GROUP BY 1
ORDER BY 2 DESC;

-- P8 · productos huérfanos
SELECT count_if(p.product_id IS NULL) AS productos_huerfanos
FROM delab_p04.raw_orders o
LEFT JOIN delab_p04.raw_products p ON o.product_id = p.product_id
WHERE nullif(trim(o.product_id), '') IS NOT NULL;
