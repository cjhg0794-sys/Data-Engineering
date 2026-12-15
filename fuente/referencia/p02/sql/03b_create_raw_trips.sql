USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.RAW;

-- Tabla raw: las 19 columnas del Parquet + dos de trazabilidad (de qué archivo y de qué mes vino cada fila).
-- Los tipos son los mismos de la tabla externa de Athena en la Misión 01 (INTEGER y FLOAT).
CREATE OR REPLACE TABLE RAW_TRIPS (
  vendorid              INTEGER,
  pickup_ts             TIMESTAMP_NTZ,
  dropoff_ts            TIMESTAMP_NTZ,
  passenger_count       INTEGER,
  trip_distance         FLOAT,
  ratecodeid            INTEGER,
  store_and_fwd_flag    STRING,
  pulocationid          INTEGER,
  dolocationid          INTEGER,
  payment_type          INTEGER,
  fare_amount           FLOAT,
  extra                 FLOAT,
  mta_tax               FLOAT,
  tip_amount            FLOAT,
  tolls_amount          FLOAT,
  improvement_surcharge FLOAT,
  total_amount          FLOAT,
  congestion_surcharge  FLOAT,
  airport_fee           FLOAT,
  source_file           STRING,   -- ruta del archivo de origen (METADATA$FILENAME)
  source_month          DATE      -- primer día del mes del archivo (como la carpeta month=MM de S3)
);
