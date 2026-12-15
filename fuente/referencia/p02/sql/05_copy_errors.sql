USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.RAW;

-- Una tabla con un defecto puesto A PROPÓSITO: borough debería ser texto, no número.
CREATE OR REPLACE TABLE ZONES_MAL (
  locationid   INTEGER,
  borough      INTEGER,     -- <- el error
  zone         STRING,
  service_zone STRING
);

-- A) Con la regla estricta: se detiene en el primer error. Lee el mensaje completo.
COPY INTO ZONES_MAL
FROM @S3_RAW/taxi_zones/
FILE_FORMAT = (FORMAT_NAME = 'FF_CSV_ZONES')
ON_ERROR = 'ABORT_STATEMENT';

-- B) Ensayo sin cargar nada: lista TODOS los errores (archivo, línea, columna y fila rechazada)
COPY INTO ZONES_MAL
FROM @S3_RAW/taxi_zones/
FILE_FORMAT = (FORMAT_NAME = 'FF_CSV_ZONES')
VALIDATION_MODE = RETURN_ERRORS;

-- C) La regla permisiva: salta las filas malas y sigue
COPY INTO ZONES_MAL
FROM @S3_RAW/taxi_zones/
FILE_FORMAT = (FORMAT_NAME = 'FF_CSV_ZONES')
ON_ERROR = 'CONTINUE';

SELECT COUNT(*) AS filas_cargadas FROM ZONES_MAL;

-- D) El historial cuenta lo que pasó
SELECT file_name, status, row_parsed, row_count, error_count, first_error_message, first_error_column_name
FROM TABLE(INFORMATION_SCHEMA.COPY_HISTORY(
       TABLE_NAME => 'ZONES_MAL',
       START_TIME => DATEADD(hour, -1, CURRENT_TIMESTAMP())))
ORDER BY last_load_time;

-- Limpieza de este ejercicio
DROP TABLE IF EXISTS ZONES_MAL;
