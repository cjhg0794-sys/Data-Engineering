USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.CORE;

-- Grano: UNA FILA = UN VIAJE de taxi amarillo que pasó las reglas R1-R4 (las de tu Misión 01).
-- Completa los huecos ___ (hay 8; mira los TODO).
CREATE OR REPLACE TABLE FACT_TRIP AS
SELECT
  pickup_ts,
  dropoff_ts,
  TO_NUMBER(TO_CHAR(pickup_ts, 'YYYYMMDD'))                     AS pickup_date_key,
  DATE_TRUNC('hour', ___)                                       AS pickup_hour_key,   -- TODO 1: ¿de qué columna?
  pulocationid                                                  AS pickup_zone_key,
  dolocationid                                                  AS dropoff_zone_key,
  CASE WHEN payment_type BETWEEN ___ AND ___ THEN payment_type ELSE ___ END AS payment_key,  -- TODO 2: 0..6 y, si no encaja, -1
  passenger_count,
  trip_distance,
  DATEDIFF('minute', pickup_ts, dropoff_ts)                     AS trip_minutes,
  fare_amount,
  tip_amount,
  total_amount,
  source_month
FROM DELAB_P02.RAW.RAW_TRIPS
WHERE pickup_ts >= source_month
  AND pickup_ts <  DATEADD(month, ___, source_month)  -- TODO 3 · R1: la subida cae dentro del mes del archivo
  AND dropoff_ts ___ pickup_ts                        -- TODO 4 · R2: la bajada no es anterior a la subida
  AND total_amount ___ 0                              -- TODO 5 · R3
  AND trip_distance ___ 0;                            -- TODO 6 · R4
