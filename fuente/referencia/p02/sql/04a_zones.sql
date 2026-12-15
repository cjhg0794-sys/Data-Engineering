USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.RAW;

-- ===== Zonas (CSV) =====
CREATE OR REPLACE TABLE RAW_ZONES (
  locationid   INTEGER,
  borough      STRING,
  zone         STRING,
  service_zone STRING,
  source_file  STRING
);

-- Un CSV no tiene nombres de campo como el Parquet: se leen por posición ($1, $2, $3, $4)
COPY INTO RAW_ZONES
FROM (SELECT $1::INTEGER, $2, $3, $4, METADATA$FILENAME FROM @S3_RAW/taxi_zones/)
FILE_FORMAT = (FORMAT_NAME = 'FF_CSV_ZONES');

SELECT COUNT(*) AS zonas FROM RAW_ZONES;
SELECT * FROM RAW_ZONES WHERE locationid IN (1, 264, 265);
