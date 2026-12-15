USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.RAW;

-- 1) Filas por mes: deben coincidir con tu Misión 01
SELECT source_month, COUNT(*) AS filas FROM RAW_TRIPS GROUP BY 1 ORDER BY 1;

-- 2) ¿Qué pasó con cada archivo?
SELECT file_name, status, row_count, row_parsed, error_count, first_error_message
FROM TABLE(INFORMATION_SCHEMA.COPY_HISTORY(
       TABLE_NAME => 'RAW_TRIPS',
       START_TIME => DATEADD(hour, -2, CURRENT_TIMESTAMP())))
ORDER BY last_load_time;

-- 3) Auditoría contra NULLs silenciosos: valores NO nulos por columna.
--    Ninguna columna debería tener 0 (eso indicaría un nombre mal escrito en el COPY).
SELECT COUNT(*)                   AS filas,
       COUNT(vendorid)            AS vendorid,
       COUNT(pickup_ts)           AS pickup_ts,
       COUNT(dropoff_ts)          AS dropoff_ts,
       COUNT(passenger_count)     AS passenger_count,
       COUNT(trip_distance)       AS trip_distance,
       COUNT(ratecodeid)          AS ratecodeid,
       COUNT(store_and_fwd_flag)  AS store_and_fwd_flag,
       COUNT(pulocationid)        AS pulocationid,
       COUNT(dolocationid)        AS dolocationid,
       COUNT(payment_type)        AS payment_type,
       COUNT(fare_amount)         AS fare_amount,
       COUNT(tip_amount)          AS tip_amount,
       COUNT(total_amount)        AS total_amount,
       COUNT(airport_fee)         AS airport_fee,
       COUNT(source_month)        AS source_month
FROM RAW_TRIPS;
