USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.RAW;

-- ===== Clima (JSON crudo en UNA columna VARIANT) =====
CREATE OR REPLACE TABLE RAW_WEATHER (
  v           VARIANT,   -- el JSON completo, tal como llegó
  source_file STRING
);

COPY INTO RAW_WEATHER
FROM (SELECT $1, METADATA$FILENAME FROM @S3_RAW/weather/)
FILE_FORMAT = (FORMAT_NAME = 'FF_JSON');

-- Mirada rápida: ':' entra a un campo y '::' lo convierte a un tipo
SELECT v:timezone::STRING            AS zona_horaria,
       v:utc_offset_seconds::INTEGER AS desfase_segundos,
       ARRAY_SIZE(v:hourly:time)     AS horas
FROM RAW_WEATHER;
