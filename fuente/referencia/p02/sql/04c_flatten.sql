-- SOLUCIÓN (evaluador): de 1 fila con tres listas a 2184 filas.
-- FLATTEN recorre la lista de horas; t.index es la posición de cada hora y GET saca el valor
-- que le corresponde en las otras dos listas.
USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.RAW;

SELECT TO_TIMESTAMP_NTZ(REPLACE(t.value::STRING, 'T', ' '), 'YYYY-MM-DD HH24:MI') AS hour_ts,
       GET(w.v:hourly:temperature_2m, t.index)::FLOAT                              AS temp_c,
       GET(w.v:hourly:precipitation,  t.index)::FLOAT                              AS precip_mm
FROM RAW_WEATHER w,
     LATERAL FLATTEN(input => w.v:hourly:time) t
ORDER BY hour_ts;
