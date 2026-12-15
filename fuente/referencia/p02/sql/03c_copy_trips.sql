USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.RAW;

-- COPY INTO con transformación: lee cada fila del Parquet como un objeto ($1) y saca cada campo por su nombre.
-- Cuidado: $1:NOMBRE distingue mayúsculas. Si el nombre está mal escrito NO falla: devuelve NULL.
COPY INTO RAW_TRIPS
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
  FROM @S3_RAW/tlc_trips/
)
FILE_FORMAT = (FORMAT_NAME = 'FF_PARQUET')
ON_ERROR = 'ABORT_STATEMENT';
