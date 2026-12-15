USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.CORE;

-- Q1 · ingresos por borough y mes
SELECT z.borough,
       d.year_month AS pickup_month,
       ROUND(SUM(f.total_amount), 2) AS ingresos
FROM FACT_TRIP f
JOIN DIM_ZONE z ON f.pickup_zone_key = z.zone_key
JOIN DIM_DATE d ON f.pickup_date_key = d.date_key
GROUP BY 1, 2
ORDER BY 1, 2;

-- Q2 · ¿la lluvia cambia las propinas? (solo tarjeta y tarifa > 0; propina ponderada)
SELECT h.is_raining AS llueve,
       COUNT(*)     AS viajes,
       ROUND(100.0 * SUM(f.tip_amount) / SUM(f.fare_amount), 2) AS propina_pct
FROM FACT_TRIP f
JOIN DIM_HOUR h ON f.pickup_hour_key = h.hour_key
WHERE f.payment_key = 1
  AND f.fare_amount > 0
GROUP BY 1
ORDER BY 1;

-- Q3 · las 3 horas con más viajes de cada borough (función de ventana)
WITH por_hora AS (
  SELECT z.borough, HOUR(f.pickup_ts) AS hora, COUNT(*) AS viajes
  FROM FACT_TRIP f
  JOIN DIM_ZONE z ON f.pickup_zone_key = z.zone_key
  GROUP BY 1, 2
),
ranking AS (
  SELECT borough, hora, viajes,
         RANK() OVER (PARTITION BY borough ORDER BY viajes DESC) AS rk
  FROM por_hora
)
SELECT borough, hora, viajes, rk
FROM ranking
WHERE rk <= 3
ORDER BY borough, rk, hora;

-- Q3 con QUALIFY (atajo propio de Snowflake: filtra sobre la función de ventana sin CTE extra)
SELECT z.borough, HOUR(f.pickup_ts) AS hora, COUNT(*) AS viajes,
       RANK() OVER (PARTITION BY z.borough ORDER BY COUNT(*) DESC) AS rk
FROM FACT_TRIP f
JOIN DIM_ZONE z ON f.pickup_zone_key = z.zone_key
GROUP BY 1, 2
QUALIFY rk <= 3
ORDER BY 1, 4, 2;
