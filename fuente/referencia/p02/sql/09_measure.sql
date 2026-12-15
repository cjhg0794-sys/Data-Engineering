USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.CORE;

-- ===== Preparación: mide de verdad (sin atajos de caché) y etiqueta tus consultas =====
ALTER SESSION SET USE_CACHED_RESULT = FALSE;     -- sin esto, repetir una consulta no ejecuta nada: devuelve el resultado guardado
ALTER SESSION SET QUERY_TAG = 'p02_medicion';    -- una etiqueta para encontrar tus consultas después

-- ===== Las cuatro consultas de medición =====
-- M1 · ingresos por borough y mes (3 meses) = tu Q1
SELECT z.borough, d.year_month, ROUND(SUM(f.total_amount), 2) AS ingresos
FROM FACT_TRIP f
JOIN DIM_ZONE z ON f.pickup_zone_key = z.zone_key
JOIN DIM_DATE d ON f.pickup_date_key = d.date_key
GROUP BY 1, 2
ORDER BY 1, 2;

-- M2 · lo mismo, solo marzo. El filtro va sobre una columna del HECHO (no de la dimensión)
SELECT z.borough, d.year_month, ROUND(SUM(f.total_amount), 2) AS ingresos
FROM FACT_TRIP f
JOIN DIM_ZONE z ON f.pickup_zone_key = z.zone_key
JOIN DIM_DATE d ON f.pickup_date_key = d.date_key
WHERE f.pickup_date_key BETWEEN 20240301 AND 20240331
GROUP BY 1, 2
ORDER BY 1, 2;

-- M3 · horas pico por borough (función de ventana) = tu Q3
SELECT z.borough, HOUR(f.pickup_ts) AS hora, COUNT(*) AS viajes,
       RANK() OVER (PARTITION BY z.borough ORDER BY COUNT(*) DESC) AS rk
FROM FACT_TRIP f
JOIN DIM_ZONE z ON f.pickup_zone_key = z.zone_key
GROUP BY 1, 2
QUALIFY rk <= 3
ORDER BY 1, 4, 2;

-- M4 · consulta más pesada a propósito: viajes duplicados exactos (agrupa por casi todas las columnas)
SELECT COUNT(*) AS grupos_duplicados, SUM(c) AS filas_en_esos_grupos
FROM (
  SELECT pickup_ts, dropoff_ts, pickup_zone_key, dropoff_zone_key, total_amount, COUNT(*) AS c
  FROM FACT_TRIP
  GROUP BY 1, 2, 3, 4, 5
  HAVING COUNT(*) > 1
);

-- ===== Lee tus mediciones (información al instante, de esta sesión) =====
WITH q AS (
  SELECT query_id,
         LEFT(query_text, 60)                          AS consulta,
         UPPER(REPLACE(warehouse_size, '-', ''))       AS tamano,
         total_elapsed_time / 1000                     AS seg_totales,
         execution_time / 1000                         AS seg_ejecucion,
         bytes_scanned,
         partitions_scanned,
         partitions_total
  FROM TABLE(INFORMATION_SCHEMA.QUERY_HISTORY_BY_SESSION(RESULT_LIMIT => 100))
  WHERE query_tag = 'p02_medicion'
    AND query_type = 'SELECT'
)
SELECT query_id, consulta, tamano,
       ROUND(seg_totales, 2)   AS seg_totales,
       ROUND(seg_ejecucion, 2) AS seg_ejecucion,
       ROUND(bytes_scanned / 1024 / 1024, 1) AS mb_escaneados,
       partitions_scanned, partitions_total,
       -- créditos que consumiría ese tamaño de warehouse si trabajara solo ese tiempo (estimación)
       ROUND(CASE tamano WHEN 'XSMALL' THEN 1 WHEN 'SMALL' THEN 2 WHEN 'MEDIUM' THEN 4 WHEN 'LARGE' THEN 8 END
             * seg_ejecucion / 3600, 6) AS creditos_estimados
FROM q
ORDER BY query_id;

-- ===== El consumo real (llega con retraso: mira esto horas después o al día siguiente) =====
SELECT warehouse_name, start_time, end_time, credits_used_compute, credits_used_cloud_services
FROM SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY
WHERE warehouse_name = 'DELAB_P02_WH'
  AND start_time >= DATEADD(day, -2, CURRENT_TIMESTAMP())
ORDER BY start_time;

-- El freno: ¿cuánto de tus 3 créditos llevas gastado?
SHOW RESOURCE MONITORS LIKE 'DELAB_P02_RM';

-- ===== Cambiar de tamaño (espera a que el warehouse se suspenda solo, ~1 minuto, para empezar con caché frío) =====
SHOW WAREHOUSES LIKE 'DELAB_P02_WH';
ALTER WAREHOUSE DELAB_P02_WH SET WAREHOUSE_SIZE = 'MEDIUM';
-- ... repite M1 a M4 ...
ALTER WAREHOUSE DELAB_P02_WH SET WAREHOUSE_SIZE = 'XSMALL';   -- ¡vuelve a XSMALL al terminar!
