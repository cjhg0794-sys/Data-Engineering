-- Q2 · ¿la lluvia cambia las propinas? (viajes pagados con tarjeta; proporción ponderada)
WITH viajes AS (
  SELECT date_trunc('hour', pickup_ts) AS hour_ts, tip_amount, fare_amount
  FROM delab_p01.curated_trips_parquet
  WHERE payment_type = 1 AND fare_amount > 0
)
SELECT w.precip_mm > 0                                          AS llueve,
       count(*)                                                 AS viajes,
       round(100.0 * sum(v.tip_amount) / sum(v.fare_amount), 2) AS propina_pct
FROM viajes v
JOIN delab_p01.curated_weather w ON v.hour_ts = w.hour_ts
GROUP BY 1
ORDER BY 1;
