# Camino B (si NO hiciste la Misión 01): trae los 5 archivos y súbelos con la MISMA estructura que dejaría ingest.py.
# Corre esto desde ~/de-lab/misiones/p02, con tu sesión de AWS iniciada y las variables de .env cargadas.
set -e                                   # si un comando falla, el script se detiene
mkdir -p data

BASE="https://d37ci6vzurychx.cloudfront.net"
for m in 01 02 03; do
  curl -fSL -o "data/yellow_tripdata_2024-$m.parquet" "$BASE/trip-data/yellow_tripdata_2024-$m.parquet"
  aws s3 cp "data/yellow_tripdata_2024-$m.parquet" "s3://$DELAB_BUCKET/raw/tlc_trips/year=2024/month=$m/" --profile admin
done

curl -fSL -o data/taxi_zone_lookup.csv "$BASE/misc/taxi_zone_lookup.csv"
aws s3 cp data/taxi_zone_lookup.csv "s3://$DELAB_BUCKET/raw/taxi_zones/" --profile admin

curl -fSL -o data/open_meteo_nyc_2024-01-01_2024-03-31.json \
  "https://archive-api.open-meteo.com/v1/archive?latitude=40.7128&longitude=-74.0060&start_date=2024-01-01&end_date=2024-03-31&hourly=temperature_2m,precipitation&timezone=America%2FNew_York"
aws s3 cp data/open_meteo_nyc_2024-01-01_2024-03-31.json "s3://$DELAB_BUCKET/raw/weather/" --profile admin
