USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.RAW;

-- Opción A · COPY INTO programado: una TASK es una "alarma" que ejecuta una sentencia en un horario.
-- Esta corre el día 5 de cada mes a las 06:00 UTC. Nace SUSPENDIDA: no corre sola mientras no la actives.
CREATE OR REPLACE TASK T_CARGA_VIAJES
  WAREHOUSE = DELAB_P02_WH
  SCHEDULE  = 'USING CRON 0 6 5 * * UTC'
AS
COPY INTO DELAB_P02.RAW.RAW_TRIPS
FROM (
  SELECT
    $1:VendorID::INTEGER,
    $1:tpep_pickup_datetime::TIMESTAMP_NTZ,
    $1:tpep_dropoff_datetime::TIMESTAMP_NTZ,
    $1:passenger_count::INTEGER,
    $1:trip_distance::FLOAT,
    $1:RatecodeID::INTEGER,
    $1:store_and_fwd_flag::STRING,
    $1:PULocationID::INTEGER,
    $1:DOLocationID::INTEGER,
    $1:payment_type::INTEGER,
    $1:fare_amount::FLOAT,
    $1:extra::FLOAT,
    $1:mta_tax::FLOAT,
    $1:tip_amount::FLOAT,
    $1:tolls_amount::FLOAT,
    $1:improvement_surcharge::FLOAT,
    $1:total_amount::FLOAT,
    $1:congestion_surcharge::FLOAT,
    $1:Airport_fee::FLOAT,
    METADATA$FILENAME,
    TO_DATE(
      REGEXP_SUBSTR(METADATA$FILENAME, 'year=([0-9]{4})', 1, 1, 'e', 1) || '-' ||
      REGEXP_SUBSTR(METADATA$FILENAME, 'month=([0-9]{2})', 1, 1, 'e', 1) || '-01'
    )
  FROM @DELAB_P02.RAW.S3_RAW/tlc_trips/
)
FILE_FORMAT = (FORMAT_NAME = 'DELAB_P02.RAW.FF_PARQUET')
ON_ERROR = 'ABORT_STATEMENT';

SHOW TASKS LIKE 'T_CARGA_VIAJES';      -- la columna state dice suspended

-- Lánzala a mano UNA vez (sin esperar al calendario)
EXECUTE TASK T_CARGA_VIAJES;

-- ¿Cómo le fue? (espera unos segundos)
SELECT name, state, scheduled_time, completed_time, error_message
FROM TABLE(INFORMATION_SCHEMA.TASK_HISTORY(TASK_NAME => 'T_CARGA_VIAJES'))
ORDER BY scheduled_time DESC
LIMIT 5;

-- ¿Cambió el conteo? (los 3 archivos ya estaban cargados: COPY los omite)
SELECT COUNT(*) AS filas FROM RAW_TRIPS;
