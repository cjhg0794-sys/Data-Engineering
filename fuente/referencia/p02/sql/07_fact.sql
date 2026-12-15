USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.CORE;

-- Grano: UNA FILA = UN VIAJE de taxi amarillo que pasó las reglas R1-R4 (las mismas de la Misión 01).
CREATE OR REPLACE TABLE FACT_TRIP AS
SELECT
  pickup_ts,
  dropoff_ts,
  TO_NUMBER(TO_CHAR(pickup_ts, 'YYYYMMDD'))                     AS pickup_date_key,   -- -> dim_date
  DATE_TRUNC('hour', pickup_ts)                                 AS pickup_hour_key,   -- -> dim_hour
  pulocationid                                                  AS pickup_zone_key,   -- -> dim_zone
  dolocationid                                                  AS dropoff_zone_key,  -- -> dim_zone (otro papel)
  CASE WHEN payment_type BETWEEN 0 AND 6 THEN payment_type ELSE -1 END AS payment_key, -- -> dim_payment
  passenger_count,
  trip_distance,
  DATEDIFF('minute', pickup_ts, dropoff_ts)                     AS trip_minutes,
  fare_amount,
  tip_amount,
  total_amount,
  source_month
FROM DELAB_P02.RAW.RAW_TRIPS
WHERE pickup_ts >= source_month
  AND pickup_ts <  DATEADD(month, 1, source_month)    -- R1: la subida cae dentro del mes del archivo
  AND dropoff_ts >= pickup_ts                         -- R2: la bajada no es anterior a la subida
  AND total_amount >= 0                               -- R3
  AND trip_distance > 0;                              -- R4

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
