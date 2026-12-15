-- Reconciliación en Athena. Ejecuta UNA consulta a la vez.

-- 1 · ¿Cuadran las capas?  raw = curated + cuarentena
SELECT (SELECT count(*) FROM delab_p04.raw_orders)        AS raw,
       (SELECT count(*) FROM ___)                          AS curated,
       (SELECT count(*) FROM ___)                          AS cuarentena;

-- 2 · ¿Por qué se apartaron las filas? (compáralo con tu MANIFEST.json)
SELECT reason, count(*) AS filas
FROM delab_p04.quarantine_orders
GROUP BY 1
ORDER BY 2 DESC;

-- 3 · Importe total de la capa curated (compáralo con "curated_amount_sum" del manifiesto)
SELECT sum(___) AS importe_curated
FROM delab_p04.curated_orders;

-- 4 · La llave debe ser única en curated: ¿algún order_id repetido?
SELECT count(*) - count(DISTINCT order_id) AS repetidos
FROM delab_p04.curated_orders;

-- 5 · ¿En qué archivos se concentra la cuarentena?
SELECT source_file, reason, count(*) AS filas
FROM delab_p04.quarantine_orders
GROUP BY 1, 2
ORDER BY 1, 3 DESC;
