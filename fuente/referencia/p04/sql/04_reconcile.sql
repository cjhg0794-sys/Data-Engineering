-- Reconciliación en Athena (solución de referencia).

-- 1 · ¿Cuadran las capas?  raw = curated + cuarentena
SELECT (SELECT count(*) FROM delab_p04.raw_orders)        AS raw,
       (SELECT count(*) FROM delab_p04.curated_orders)    AS curated,
       (SELECT count(*) FROM delab_p04.quarantine_orders) AS cuarentena;

-- 2 · Motivos de la cuarentena
SELECT reason, count(*) AS filas
FROM delab_p04.quarantine_orders
GROUP BY 1
ORDER BY 2 DESC;

-- 3 · Importe total de la capa curated
SELECT sum(amount) AS importe_curated
FROM delab_p04.curated_orders;

-- 4 · La llave debe ser única en curated
SELECT count(*) - count(DISTINCT order_id) AS repetidos
FROM delab_p04.curated_orders;

-- 5 · Cuarentena por archivo y motivo
SELECT source_file, reason, count(*) AS filas
FROM delab_p04.quarantine_orders
GROUP BY 1, 2
ORDER BY 1, 3 DESC;
