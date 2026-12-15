DROP INDEX IF EXISTS idx_curated_pickup_ts;            -- para poder repetir este archivo
ANALYZE curated_trips;

-- 1) Consulta SELECTIVA (una hora de un día): ¿cómo la resuelve PostgreSQL SIN índice?
EXPLAIN (ANALYZE, BUFFERS)
SELECT count(*), sum(total_amount)
FROM curated_trips
WHERE pickup_ts >= '2024-01-15 08:00' AND pickup_ts < '2024-01-15 09:00';

-- 2) Crea el índice, actualiza estadísticas y repite el MISMO EXPLAIN
CREATE INDEX idx_curated_pickup_ts ON curated_trips (pickup_ts);
ANALYZE curated_trips;

EXPLAIN (ANALYZE, BUFFERS)
SELECT count(*), sum(total_amount)
FROM curated_trips
WHERE pickup_ts >= '2024-01-15 08:00' AND pickup_ts < '2024-01-15 09:00';

-- 3) Consulta ANALÍTICA (casi todas las filas): ¿ayuda el índice?
EXPLAIN (ANALYZE, BUFFERS)
SELECT z.borough, t.pickup_month, round(sum(t.total_amount), 2) AS ingresos
FROM curated_trips t
JOIN zones z ON t.pulocationid = z.locationid
GROUP BY 1, 2
ORDER BY 1, 2;
