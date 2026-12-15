USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.RAW;

-- ¿Qué columnas y tipos ve Snowflake dentro de los Parquet? Copia los NOMBRES EXACTOS (mayúsculas incluidas).
SELECT column_name, type, nullable
FROM TABLE(INFER_SCHEMA(LOCATION => '@S3_RAW/tlc_trips/', FILE_FORMAT => 'FF_PARQUET'))
ORDER BY order_id;
