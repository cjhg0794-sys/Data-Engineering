-- Q1 · ingresos por borough y mes
SELECT z.borough, t.pickup_month, round(sum(t.total_amount), 2) AS ingresos
FROM curated_trips t
JOIN zones z ON t.pulocationid = z.locationid
GROUP BY 1, 2
ORDER BY 1, 2;

-- Q3 · las 3 horas con más viajes de cada borough
WITH por_hora AS (
  SELECT z.borough, extract(hour FROM t.pickup_ts)::int AS hora, count(*) AS viajes
  FROM curated_trips t
  JOIN zones z ON t.pulocationid = z.locationid
  GROUP BY 1, 2
),
ranking AS (
  SELECT borough, hora, viajes,
         rank() OVER (PARTITION BY borough ORDER BY viajes DESC) AS rk
  FROM por_hora
)
SELECT borough, hora, viajes, rk
FROM ranking
WHERE rk <= 3
ORDER BY borough, rk, hora;
