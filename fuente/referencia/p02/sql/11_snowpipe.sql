USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.RAW;

-- Opción B · Snowpipe: carga continua. Cada archivo nuevo en s3://TU-BUCKET/raw/pipe_demo/ se carga solo.
CREATE TABLE IF NOT EXISTS PIPE_DEMO (
  v           VARIANT,
  source_file STRING,
  loaded_at   TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

CREATE PIPE IF NOT EXISTS PIPE_DEMO_P
  AUTO_INGEST = TRUE      -- Snowflake crea una cola (SQS) que S3 avisará cuando llegue un archivo
AS
COPY INTO DELAB_P02.RAW.PIPE_DEMO (v, source_file)
FROM (SELECT $1, METADATA$FILENAME FROM @DELAB_P02.RAW.S3_RAW/pipe_demo/)
FILE_FORMAT = (FORMAT_NAME = 'DELAB_P02.RAW.FF_JSON');

-- Copia el valor de la columna notification_channel: es el ARN de la cola SQS
SHOW PIPES LIKE 'PIPE_DEMO_P' IN SCHEMA DELAB_P02.RAW;

-- Después de configurar S3 y subir un archivo (guía): ¿llegó?
SELECT SYSTEM$PIPE_STATUS('DELAB_P02.RAW.PIPE_DEMO_P');
SELECT v:id::INTEGER AS id, v:mensaje::STRING AS mensaje, source_file, loaded_at FROM PIPE_DEMO ORDER BY loaded_at;

-- Si subiste archivos ANTES de crear el pipe, o no llega nada: este comando le pide que cargue lo que ya está en la carpeta
-- ALTER PIPE PIPE_DEMO_P REFRESH;
