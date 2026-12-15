USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.CORE;

-- dim_zone: una fila por zona de taxi (la llave es el código que ya traen los viajes)
CREATE OR REPLACE TABLE DIM_ZONE AS
SELECT locationid AS zone_key, borough, zone, service_zone
FROM DELAB_P02.RAW.RAW_ZONES;

-- dim_date: una fila por día del 2024-01-01 al 2024-03-31 (91 días); la inventamos con un generador
CREATE OR REPLACE TABLE DIM_DATE AS
WITH dias AS (
  SELECT DATEADD(day, ROW_NUMBER() OVER (ORDER BY SEQ4()) - 1, DATE '2024-01-01') AS d
  FROM TABLE(GENERATOR(ROWCOUNT => 91))
)
SELECT TO_NUMBER(TO_CHAR(d, 'YYYYMMDD')) AS date_key,
       d                                  AS date,
       TO_CHAR(d, 'YYYY-MM')              AS year_month,
       DAYNAME(d)                         AS day_name,
       DAYOFWEEKISO(d)                    AS dow_iso,          -- 1 = lunes ... 7 = domingo
       DAYOFWEEKISO(d) >= 6               AS is_weekend
FROM dias;

-- dim_hour: una fila por hora de clima (2184), con temperatura, lluvia y la bandera "llueve"
CREATE OR REPLACE TABLE DIM_HOUR AS
WITH horas AS (
  SELECT TO_TIMESTAMP_NTZ(REPLACE(t.value::STRING, 'T', ' '), 'YYYY-MM-DD HH24:MI') AS hour_ts,
         GET(w.v:hourly:temperature_2m, t.index)::FLOAT                              AS temp_c,
         GET(w.v:hourly:precipitation,  t.index)::FLOAT                              AS precip_mm
  FROM DELAB_P02.RAW.RAW_WEATHER w,
       LATERAL FLATTEN(input => w.v:hourly:time) t
)
SELECT hour_ts                                  AS hour_key,
       TO_NUMBER(TO_CHAR(hour_ts, 'YYYYMMDD'))  AS date_key,
       HOUR(hour_ts)                            AS hour_of_day,
       temp_c,
       precip_mm,
       COALESCE(precip_mm, 0) > 0               AS is_raining
FROM horas;

-- dim_payment: códigos del diccionario de datos de la TLC (+ una fila para lo que no encaje)
CREATE OR REPLACE TABLE DIM_PAYMENT AS
SELECT * FROM VALUES
  (0,  'Flex Fare'),
  (1,  'Tarjeta de crédito'),
  (2,  'Efectivo'),
  (3,  'Sin cargo'),
  (4,  'Disputa'),
  (5,  'Desconocido'),
  (6,  'Viaje anulado'),
  (-1, 'Sin clasificar')
AS t(payment_key, payment_name);

-- Comprobación de tamaños: 265, 91, 2184 y 8
SELECT 'dim_zone' AS tabla, COUNT(*) AS filas FROM DIM_ZONE
UNION ALL SELECT 'dim_date',    COUNT(*) FROM DIM_DATE
UNION ALL SELECT 'dim_hour',    COUNT(*) FROM DIM_HOUR
UNION ALL SELECT 'dim_payment', COUNT(*) FROM DIM_PAYMENT;
