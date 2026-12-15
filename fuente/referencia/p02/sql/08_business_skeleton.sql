USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.CORE;

-- Q1 · ¿cuánto ingreso genera cada borough por mes?
SELECT z.borough,
       d.___ AS pickup_month,                         -- TODO 1: la columna AAAA-MM de dim_date
       ROUND(SUM(f.___), 2) AS ingresos               -- TODO 2: la columna del dinero total
FROM FACT_TRIP f
JOIN DIM_ZONE z ON f.pickup_zone_key = z.___          -- TODO 3: la llave de dim_zone
JOIN DIM_DATE d ON f.pickup_date_key = d.date_key
GROUP BY 1, 2
ORDER BY 1, 2;

-- Q2 · ¿la lluvia cambia las propinas? (solo viajes pagados con tarjeta y tarifa > 0)
SELECT h.___ AS llueve,                               -- TODO 4: la bandera de lluvia
       COUNT(*) AS viajes,
       ROUND(100.0 * SUM(f.___) / SUM(f.___), 2) AS propina_pct   -- TODO 5: propina total / tarifa total
FROM FACT_TRIP f
JOIN DIM_HOUR h ON f.pickup_hour_key = h.hour_key
WHERE f.payment_key = ___                             -- TODO 6: el código de "Tarjeta de crédito"
  AND f.fare_amount > 0
GROUP BY 1
ORDER BY 1;

-- Q3 · las 3 horas con más viajes de cada borough
WITH por_hora AS (
  SELECT z.borough, HOUR(f.pickup_ts) AS hora, COUNT(*) AS viajes
  FROM FACT_TRIP f
  JOIN DIM_ZONE z ON f.pickup_zone_key = z.zone_key
  GROUP BY 1, 2
),
ranking AS (
  SELECT borough, hora, viajes,
         ___() OVER (PARTITION BY ___ ORDER BY ___ DESC) AS rk      -- TODO 7: función, partición y orden
  FROM por_hora
)
SELECT borough, hora, viajes, rk
FROM ranking
WHERE rk <= 3
ORDER BY borough, rk, hora;
