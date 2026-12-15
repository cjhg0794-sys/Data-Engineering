USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.CORE;

-- dim_zone y dim_payment ya los tienes en la guía. Aquí completa dim_date y dim_hour (huecos ___).

-- dim_date: una fila por día del 2024-01-01 al 2024-03-31
CREATE OR REPLACE TABLE DIM_DATE AS
WITH dias AS (
  SELECT DATEADD(day, ROW_NUMBER() OVER (ORDER BY SEQ4()) - 1, DATE '___') AS d     -- TODO 1: primer día
  FROM TABLE(GENERATOR(ROWCOUNT => ___))                                             -- TODO 2: cuántos días son
)
SELECT TO_NUMBER(TO_CHAR(d, 'YYYYMMDD')) AS date_key,
       d                                  AS date,
       TO_CHAR(d, '___')                  AS year_month,                             -- TODO 3: formato AAAA-MM
       DAYNAME(d)                         AS day_name,
       DAYOFWEEKISO(d)                    AS dow_iso,
       DAYOFWEEKISO(d) >= 6               AS is_weekend
FROM dias;

-- dim_hour: una fila por hora de clima, con la bandera "llueve" (precip_mm > 0)
CREATE OR REPLACE TABLE DIM_HOUR AS
WITH horas AS (
  -- TODO 4: pega aquí tu SELECT con FLATTEN del paso anterior (hour_ts, temp_c, precip_mm)
)
SELECT hour_ts                                  AS hour_key,
       TO_NUMBER(TO_CHAR(hour_ts, 'YYYYMMDD'))  AS date_key,
       HOUR(hour_ts)                            AS hour_of_day,
       temp_c,
       precip_mm,
       COALESCE(precip_mm, 0) ___ 0             AS is_raining                        -- TODO 5: ¿qué comparación?
FROM horas;
