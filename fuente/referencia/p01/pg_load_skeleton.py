"""Opción C · carga enero de la copia local (data/) a PostgreSQL en RDS con COPY.

Antes:  set -a; source .env; set +a      # carga PGHOST, PGUSER, PGPASSWORD, PGDATABASE, PGSSLMODE
Uso:    uv run python pg_load.py                             # solo enero de 2024 (≈ 3 M de filas)
        uv run python pg_load.py 2024-01 2024-02 2024-03     # opcional: los tres meses
"""
import csv
import sys
import time
from datetime import date
from pathlib import Path

import psycopg
import pyarrow.parquet as pq

DATA = Path("data")
# Solo las columnas que necesitan Q1 y Q3 (con el nombre exacto del Parquet, mayúsculas incluidas).
COLUMNAS = ["tpep_pickup_datetime", "tpep_dropoff_datetime", "PULocationID",
            "payment_type", "fare_amount", "tip_amount", "total_amount", "trip_distance"]

CREAR_TABLAS = [
    """CREATE TABLE IF NOT EXISTS raw_trips (
        source_month   date NOT NULL,        -- mes del archivo de origen (día 1)
        pickup_ts      timestamp,
        dropoff_ts     timestamp,
        pulocationid   integer,
        payment_type   integer,
        fare_amount    numeric(12, 2),
        tip_amount     numeric(12, 2),
        total_amount   numeric(12, 2),
        trip_distance  double precision
    )""",
    """CREATE TABLE IF NOT EXISTS zones (
        locationid    integer PRIMARY KEY,
        borough       text,
        zone          text,
        service_zone  text
    )""",
]


def cargar_zonas(cur) -> int:
    """Las 265 zonas: se vacía y se recarga (también idempotente). Mira cómo se usa COPY aquí."""
    cur.execute("TRUNCATE zones")
    with open(DATA / "taxi_zones" / "taxi_zone_lookup.csv", newline="", encoding="utf-8-sig") as f:
        with cur.copy("COPY zones (locationid, borough, zone, service_zone) FROM STDIN") as copy:
            for z in csv.DictReader(f):
                copy.write_row((int(z["LocationID"]), z["Borough"], z["Zone"], z["service_zone"]))
    cur.execute("SELECT count(*) FROM zones")
    return cur.fetchone()[0]


def cargar_mes(cur, ym: str) -> int:
    """Reemplaza el mes `ym` (AAAA-MM) de raw_trips. Devuelve cuántas filas cargó."""
    anio, mes = ym.split("-")
    archivo = DATA / "tlc_trips" / f"year={anio}" / f"month={mes}" / f"yellow_tripdata_{ym}.parquet"
    primer_dia = date(int(anio), int(mes), 1)

    # TODO 2 · idempotencia: antes de cargar, borra lo que ya hubiera de ese mes
    #          (DELETE ... WHERE source_month = %s, con el parámetro (primer_dia,)).
    ___

    cargadas = 0
    with cur.copy("COPY raw_trips (source_month, pickup_ts, dropoff_ts, pulocationid, payment_type, "
                  "fare_amount, tip_amount, total_amount, trip_distance) FROM STDIN") as copy:
        for lote in pq.ParquetFile(archivo).iter_batches(batch_size=100_000, columns=COLUMNAS):
            columnas = lote.to_pydict()          # {"PULocationID": [237, 140, ...], ...}: columnas, no filas
            # TODO 3 · COPY necesita FILAS: recórrelas y escribe cada una con copy.write_row((primer_dia, ...)).
            #          Los valores van en el mismo orden que COLUMNAS.
            ___
            cargadas += lote.num_rows
    return cargadas


def main(meses: list[str]) -> int:
    inicio = time.perf_counter()
    # TODO 1 · abre la conexión SIN escribir host ni contraseña: psycopg lee las variables PG* del entorno.
    with ___ as conn, conn.cursor() as cur:
        for ddl in CREAR_TABLAS:
            cur.execute(ddl)
        print(f"zonas: {cargar_zonas(cur)} filas")
        for ym in meses:
            t = time.perf_counter()
            n = cargar_mes(cur, ym)
            print(f"{ym}: {n:,} filas cargadas en {time.perf_counter() - t:.1f} s".replace(",", " "))
    print(f"listo en {time.perf_counter() - inicio:.1f} s (transacción confirmada)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["2024-01"]))
