USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.CORE;

-- Las filas que NO entraron, con la PRIMERA regla que incumplen (así no borras sin rastro)
CREATE OR REPLACE TABLE TRIPS_REJECTED AS
SELECT t.*,
  CASE
    WHEN NOT COALESCE(t.pickup_ts >= t.source_month AND t.pickup_ts < DATEADD(month, 1, t.source_month), FALSE) THEN 'R1 fuera de mes'
    WHEN NOT COALESCE(t.dropoff_ts >= t.pickup_ts, FALSE)  THEN 'R2 bajada antes que subida'
    WHEN NOT COALESCE(t.total_amount >= 0, FALSE)          THEN 'R3 total negativo'
    WHEN NOT COALESCE(t.trip_distance > 0, FALSE)          THEN 'R4 distancia no positiva'
  END AS rejected_rule
FROM DELAB_P02.RAW.RAW_TRIPS t
WHERE NOT COALESCE(
        t.pickup_ts >= t.source_month AND t.pickup_ts < DATEADD(month, 1, t.source_month)
        AND t.dropoff_ts >= t.pickup_ts AND t.total_amount >= 0 AND t.trip_distance > 0,
      FALSE);

-- 1) Conciliación: raw = hechos + rechazadas
SELECT (SELECT COUNT(*) FROM DELAB_P02.RAW.RAW_TRIPS) AS raw,
       (SELECT COUNT(*) FROM FACT_TRIP)               AS hechos,
       (SELECT COUNT(*) FROM TRIPS_REJECTED)          AS rechazadas;

-- 2) Hechos por mes (deben igualar tu tabla curated de la Misión 01)
SELECT source_month, COUNT(*) AS filas FROM FACT_TRIP GROUP BY 1 ORDER BY 1;

-- 3) Rechazadas por primera regla incumplida
SELECT rejected_rule, COUNT(*) AS filas FROM TRIPS_REJECTED GROUP BY 1 ORDER BY 1;

-- 4) Huérfanos: viajes cuya llave no existe en la dimensión (Snowflake NO impone las llaves foráneas)
SELECT 'zona de subida' AS llave, COUNT(*) AS huerfanos
FROM FACT_TRIP f LEFT JOIN DIM_ZONE z ON f.pickup_zone_key = z.zone_key WHERE z.zone_key IS NULL
UNION ALL
SELECT 'zona de bajada', COUNT(*)
FROM FACT_TRIP f LEFT JOIN DIM_ZONE z ON f.dropoff_zone_key = z.zone_key WHERE z.zone_key IS NULL
UNION ALL
SELECT 'fecha', COUNT(*)
FROM FACT_TRIP f LEFT JOIN DIM_DATE d ON f.pickup_date_key = d.date_key WHERE d.date_key IS NULL
UNION ALL
SELECT 'hora', COUNT(*)
FROM FACT_TRIP f LEFT JOIN DIM_HOUR h ON f.pickup_hour_key = h.hour_key WHERE h.hour_key IS NULL
UNION ALL
SELECT 'pago', COUNT(*)
FROM FACT_TRIP f LEFT JOIN DIM_PAYMENT p ON f.payment_key = p.payment_key WHERE p.payment_key IS NULL;
