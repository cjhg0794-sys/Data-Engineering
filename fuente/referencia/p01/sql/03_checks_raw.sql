-- 1) Filas por archivo (partición): contrástalas con los metadatos del Parquet local
SELECT year, month, count(*) AS filas
FROM delab_p01.raw_tlc_trips
GROUP BY year, month
ORDER BY year, month;

-- 2) Las cuatro reglas de limpieza, por mes de archivo
WITH base AS (
  SELECT tpep_pickup_datetime, tpep_dropoff_datetime, total_amount, trip_distance, year, month,
         date_parse(year || '-' || month || '-01', '%Y-%m-%d') AS ini_mes
  FROM delab_p01.raw_tlc_trips
)
SELECT year, month,
       count(*)                                                        AS filas,
       count_if(tpep_pickup_datetime < ini_mes
             OR tpep_pickup_datetime >= date_add('month', 1, ini_mes)) AS r1_fuera_de_mes,
       count_if(tpep_dropoff_datetime < tpep_pickup_datetime)          AS r2_bajada_antes_que_subida,
       count_if(total_amount < 0)                                      AS r3_total_negativo,
       count_if(trip_distance <= 0)                                    AS r4_distancia_no_positiva
FROM base
GROUP BY year, month
ORDER BY year, month;
