-- Opción B · Tabla Apache Iceberg (partición oculta por mes de pickup_ts)
CREATE TABLE delab_p01.curated_trips_iceberg
WITH (
  table_type = 'ICEBERG',
  is_external = false,
  location = 's3://TU-BUCKET/curated/trips_iceberg/',
  format = 'PARQUET',
  write_compression = 'ZSTD',
  partitioning = ARRAY['month(pickup_ts)']
) AS
SELECT
  vendorid,
  tpep_pickup_datetime                                              AS pickup_ts,
  tpep_dropoff_datetime                                             AS dropoff_ts,
  passenger_count,
  trip_distance,
  ratecodeid,
  store_and_fwd_flag,
  pulocationid,
  dolocationid,
  payment_type,
  fare_amount,
  extra,
  mta_tax,
  tip_amount,
  tolls_amount,
  improvement_surcharge,
  total_amount,
  congestion_surcharge,
  airport_fee,
  date_diff('minute', tpep_pickup_datetime, tpep_dropoff_datetime)  AS trip_minutes,
  date_format(tpep_pickup_datetime, '%Y-%m')                        AS pickup_month
FROM delab_p01.raw_tlc_trips
WHERE tpep_pickup_datetime >= date_parse(year || '-' || month || '-01', '%Y-%m-%d')
  AND tpep_pickup_datetime <  date_add('month', 1, date_parse(year || '-' || month || '-01', '%Y-%m-%d'))
  AND tpep_dropoff_datetime >= tpep_pickup_datetime
  AND total_amount >= 0
  AND trip_distance > 0
;
