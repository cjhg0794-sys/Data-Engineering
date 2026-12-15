USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.RAW;

-- COPY INTO con transformación. Completa los huecos ___ (hay 5; mira los TODO).
-- Recuerda: $1:NOMBRE distingue mayúsculas, y un nombre mal escrito devuelve NULL sin avisar.
COPY INTO RAW_TRIPS
FROM (
  SELECT
    $1:VendorID::INTEGER,
    $1:___::TIMESTAMP_NTZ,                 -- TODO 1: hora de subida (nombre exacto del Parquet)
    $1:___::TIMESTAMP_NTZ,                 -- TODO 1: hora de bajada
    $1:passenger_count::INTEGER,
    $1:trip_distance::FLOAT,
    $1:RatecodeID::INTEGER,
    $1:store_and_fwd_flag::STRING,
    $1:___::INTEGER,                       -- TODO 1: zona de subida (¡ojo con las mayúsculas!)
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
    ___,                                   -- TODO 2: la ruta del archivo de origen (columna de metadatos)
    TO_DATE(
      REGEXP_SUBSTR(METADATA$FILENAME, 'year=([0-9]{4})', 1, 1, 'e', 1) || '-' ||
      REGEXP_SUBSTR(METADATA$FILENAME, '___', 1, 1, 'e', 1) || '-01'    -- TODO 3: el patrón del mes (2 dígitos)
    )
  FROM @S3_RAW/tlc_trips/
)
FILE_FORMAT = (FORMAT_NAME = 'FF_PARQUET')
ON_ERROR = 'ABORT_STATEMENT';
