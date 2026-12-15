-- Zonas: CSV con comillas -> OpenCSVSerDe lee todo como texto (se convierte después)
CREATE EXTERNAL TABLE IF NOT EXISTS delab_p01.raw_taxi_zones (
  locationid    string,
  borough       string,
  zone          string,
  service_zone  string
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES ('separatorChar' = ',', 'quoteChar' = '"', 'escapeChar' = '\\')
STORED AS TEXTFILE
LOCATION 's3://TU-BUCKET/raw/taxi_zones/'
TBLPROPERTIES ('skip.header.line.count' = '1');

-- Clima: el JSON crudo, una línea = una fila de texto (el esquema se aplica al leer)
CREATE EXTERNAL TABLE IF NOT EXISTS delab_p01.raw_weather_json (
  line string
)
STORED AS TEXTFILE
LOCATION 's3://TU-BUCKET/raw/weather/';

-- Mirada rápida a las dos tablas
SELECT * FROM delab_p01.raw_taxi_zones WHERE locationid IN ('1', '264', '265');

SELECT json_extract_scalar(line, '$.timezone')                                   AS zona_horaria,
       json_extract_scalar(line, '$.utc_offset_seconds')                         AS desfase_segundos,
       cardinality(CAST(json_extract(line, '$.hourly.time') AS ARRAY(VARCHAR)))  AS horas
FROM delab_p01.raw_weather_json;
