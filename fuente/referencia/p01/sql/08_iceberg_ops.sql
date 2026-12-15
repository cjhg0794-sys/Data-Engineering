-- Qué snapshots tiene la tabla
SELECT committed_at, snapshot_id, operation
FROM "delab_p01"."curated_trips_iceberg$snapshots"
ORDER BY committed_at;

-- Republicar marzo: borrar el mes y volver a insertarlo (cada sentencia es una transacción)
DELETE FROM delab_p01.curated_trips_iceberg
WHERE pickup_ts >= TIMESTAMP '2024-03-01 00:00:00'
  AND pickup_ts <  TIMESTAMP '2024-04-01 00:00:00';

-- (aquí va tu INSERT INTO ... SELECT ... con el SELECT del curated, añadiendo: AND year = '2024' AND month = '03')

-- Viaje en el tiempo: cuenta de filas antes y después
SELECT count(*) FROM delab_p01.curated_trips_iceberg FOR VERSION AS OF 1234567890123456789;
SELECT count(*) FROM delab_p01.curated_trips_iceberg FOR TIMESTAMP AS OF (current_timestamp - interval '15' minute);

-- Evolución de esquema sin reescribir datos
ALTER TABLE delab_p01.curated_trips_iceberg ADD COLUMNS (cost_per_mile double);
