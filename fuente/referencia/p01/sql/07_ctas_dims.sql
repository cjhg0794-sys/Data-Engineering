-- Dimensiones pequeñas para todas las opciones
CREATE TABLE delab_p01.curated_zones
WITH (format = 'PARQUET', write_compression = 'SNAPPY', external_location = 's3://TU-BUCKET/curated/zones/') AS
SELECT CAST(locationid AS integer) AS locationid, borough, zone, service_zone
FROM delab_p01.raw_taxi_zones;

CREATE TABLE delab_p01.curated_weather
WITH (format = 'PARQUET', write_compression = 'SNAPPY', external_location = 's3://TU-BUCKET/curated/weather/') AS
SELECT date_parse(t.ts, '%Y-%m-%dT%H:%i') AS hour_ts,
       t.temp_c,
       t.precip_mm
FROM delab_p01.raw_weather_json
CROSS JOIN UNNEST(
  CAST(json_extract(line, '$.hourly.time') AS ARRAY(VARCHAR)),
  CAST(json_extract(line, '$.hourly.temperature_2m') AS ARRAY(DOUBLE)),
  CAST(json_extract(line, '$.hourly.precipitation') AS ARRAY(DOUBLE))
) AS t(ts, temp_c, precip_mm);
