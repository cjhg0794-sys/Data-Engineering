-- Opción C · capa curated en PostgreSQL: las MISMAS reglas R1–R4 que en Athena.
-- source_month es el mes del archivo de origen (día 1), como la carpeta month=MM de S3.
DROP TABLE IF EXISTS curated_trips;

CREATE TABLE curated_trips AS
SELECT pickup_ts, dropoff_ts, pulocationid, payment_type,
       fare_amount, tip_amount, total_amount, trip_distance,
       to_char(pickup_ts, 'YYYY-MM') AS pickup_month
FROM raw_trips
WHERE pickup_ts >= source_month
  AND pickup_ts <  source_month + interval '1 month'   -- R1: la subida cae dentro del mes del archivo
  AND dropoff_ts >= pickup_ts                          -- R2: la bajada no es anterior a la subida
  AND total_amount >= 0                                -- R3
  AND trip_distance > 0;                               -- R4

ANALYZE curated_trips;                                 -- actualiza las estadísticas del planificador

SELECT pickup_month, count(*) AS filas FROM curated_trips GROUP BY 1 ORDER BY 1;
