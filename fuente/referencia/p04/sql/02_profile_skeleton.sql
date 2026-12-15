-- Perfilado de raw_orders con SQL. Ejecuta UNA consulta a la vez y anota lo que veas en docs/hallazgos.md.
-- "$path" es una columna oculta de Athena: la ruta del archivo de donde salió cada fila.

-- P1 · filas por archivo
SELECT regexp_extract("$path", '[^/]+$') AS archivo, count(*) AS filas
FROM delab_p04.raw_orders
GROUP BY 1
ORDER BY 1;

-- P2 · la llave: ¿cuántos order_id se repiten?
SELECT count(*)                       AS filas,
       count(DISTINCT ___)            AS ids_distintos,
       count(*) - count(DISTINCT ___) AS repetidos
FROM delab_p04.raw_orders;

-- P3 · vacíos en las llaves (según el caso llegan como '' o como NULL: esto cubre los dos)
SELECT count_if(nullif(trim(customer_id), '') IS NULL) AS sin_cliente,
       count_if(___)                                   AS sin_producto
FROM delab_p04.raw_orders;

-- P4 · tipos: ¿qué columnas "numéricas" traen otra cosa, y en qué archivo?
SELECT regexp_extract("$path", '[^/]+$')                        AS archivo,
       count_if(TRY_CAST(quantity AS integer) IS NULL)          AS cantidad_no_entera,
       count_if(TRY_CAST(amount AS decimal(12,2)) IS NULL)      AS importe_no_numerico
FROM delab_p04.raw_orders
GROUP BY 1
ORDER BY 1;

-- P5 · fechas: ¿cuántas se leen en formato ISO, cuántas en el del proveedor y cuántas en ninguno?
-- try(...) devuelve NULL en vez de fallar cuando la fecha no existe.
SELECT count_if(try(date_parse(order_ts, '%Y-%m-%dT%H:%i:%s')) IS NOT NULL)                     AS formato_iso,
       count_if(try(date_parse(order_ts, '%Y-%m-%dT%H:%i:%s')) IS NULL
            AND try(date_parse(order_ts, '%d/%m/%Y %H:%i')) IS NOT NULL)                         AS formato_proveedor,
       count_if(___ IS NULL AND ___ IS NULL)                                                     AS ilegibles
FROM delab_p04.raw_orders;

-- P6 · rango de fechas legibles (formato ISO): ¿alguna cae fuera de enero de 2024?
WITH t AS (
  SELECT try(date_parse(order_ts, '%Y-%m-%dT%H:%i:%s')) AS ts FROM delab_p04.raw_orders
)
SELECT min(ts) AS primera,
       max(ts) AS ultima,
       count_if(ts < TIMESTAMP '2024-01-01 00:00:00' OR ts >= TIMESTAMP '___') AS fuera_de_enero
FROM t;

-- P7 · valores distintos del estado (¡mira cuántos hay!)
SELECT status, count(*) AS filas
FROM delab_p04.raw_orders
GROUP BY 1
ORDER BY 2 DESC
LIMIT 15;

-- P8 · productos huérfanos: ids con valor que NO existen en el catálogo
SELECT count_if(p.product_id IS NULL) AS productos_huerfanos
FROM delab_p04.raw_orders o
LEFT JOIN delab_p04.raw_products p ON o.product_id = p.product_id
WHERE nullif(trim(o.product_id), '') IS NOT NULL;
