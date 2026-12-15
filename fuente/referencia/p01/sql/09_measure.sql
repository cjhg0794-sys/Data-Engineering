-- M1 · ingresos por borough y mes (3 meses)
SELECT z.borough, t.pickup_month, round(sum(t.total_amount), 2) AS ingresos
FROM delab_p01.curated_trips_parquet t
JOIN delab_p01.curated_zones z ON t.pulocationid = z.locationid
GROUP BY 1, 2
ORDER BY 1, 2;

-- M2 · lo mismo, solo marzo (¿se nota la poda de particiones?)
SELECT z.borough, t.pickup_month, round(sum(t.total_amount), 2) AS ingresos
FROM delab_p01.curated_trips_parquet t
JOIN delab_p01.curated_zones z ON t.pulocationid = z.locationid
WHERE t.pickup_month = '2024-03'
GROUP BY 1, 2
ORDER BY 1, 2;

-- M3 · las 3 horas con más viajes por borough (funciones de ventana)
WITH por_hora AS (
  SELECT z.borough, hour(t.pickup_ts) AS hora, count(*) AS viajes
  FROM delab_p01.curated_trips_parquet t
  JOIN delab_p01.curated_zones z ON t.pulocationid = z.locationid
  GROUP BY 1, 2
),
ranking AS (
  SELECT borough, hora, viajes, rank() OVER (PARTITION BY borough ORDER BY viajes DESC) AS rk
  FROM por_hora
)
SELECT borough, hora, viajes, rk
FROM ranking
WHERE rk <= 3
ORDER BY borough, rk, hora;

-- M1e · como M1 pero SOLO ENERO (para comparar con la opción C, que carga solo enero)
SELECT z.borough, t.pickup_month, round(sum(t.total_amount), 2) AS ingresos
FROM delab_p01.curated_trips_parquet t
JOIN delab_p01.curated_zones z ON t.pulocationid = z.locationid
WHERE t.pickup_month = '2024-01'
GROUP BY 1, 2
ORDER BY 1, 2;

-- M3e · como M3 pero SOLO ENERO (para comparar con la opción C)
WITH por_hora AS (
  SELECT z.borough, hour(t.pickup_ts) AS hora, count(*) AS viajes
  FROM delab_p01.curated_trips_parquet t
  JOIN delab_p01.curated_zones z ON t.pulocationid = z.locationid
  WHERE t.pickup_month = '2024-01'
  GROUP BY 1, 2
),
ranking AS (
  SELECT borough, hora, viajes, rank() OVER (PARTITION BY borough ORDER BY viajes DESC) AS rk
  FROM por_hora
)
SELECT borough, hora, viajes, rk
FROM ranking
WHERE rk <= 3
ORDER BY borough, rk, hora;
