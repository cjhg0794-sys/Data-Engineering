"""Ingesta idempotente de Taxi City -> S3 (capa raw).

Uso:  uv run python ingest.py --months 2024-01 2024-02 2024-03
"""
from __future__ import annotations

import argparse
import os
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

import boto3
import requests

TLC_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_{ym}.parquet"
ZONES_URL = "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv"
WEATHER_URL = (
    "https://archive-api.open-meteo.com/v1/archive?latitude=40.7128&longitude=-74.0060"
    "&start_date=2024-01-01&end_date=2024-03-31"
    "&hourly=temperature_2m,precipitation&timezone=America%2FNew_York"
)


@dataclass(frozen=True)
class Source:
    name: str
    url: str
    key: str  # dónde vive en S3


def build_sources(months: list[str]) -> list[Source]:
    """TODO 1: un Source por mes + zonas + clima.
    Claves en S3:
      raw/tlc_trips/year=YYYY/month=MM/yellow_tripdata_YYYY-MM.parquet
      raw/taxi_zones/taxi_zone_lookup.csv
      raw/weather/open_meteo_nyc_2024-01-01_2024-03-31.json
    """
    raise NotImplementedError


def http_session() -> requests.Session:
    """TODO 2: Session con reintentos y espera creciente ante 429 y errores 5xx."""
    raise NotImplementedError


def remote_fingerprint(http, url):
    """TODO 3: HEAD a la fuente -> (tamaño o None, huella).
    Huella = ETag; si no hay, tamaño + Last-Modified; si tampoco, algo estable que identifique la URL."""
    raise NotImplementedError


def already_ingested(s3, bucket, key, fingerprint) -> bool:
    """TODO 4: ¿ya está en S3 con la misma huella? (head_object)
    404 = no existe -> False. Cualquier otro error: no lo escondas."""
    raise NotImplementedError


def download(http, url, dest: Path, expected_size, attempts: int = 4) -> int:
    """TODO 5: descarga en streaming, valida el tamaño y reintenta con espera creciente + azar."""
    raise NotImplementedError


def upload(s3, bucket, path: Path, key, fingerprint) -> None:
    """TODO 6: sube el archivo guardando la huella como metadato del objeto."""
    raise NotImplementedError


def main(argv=None) -> int:
    """TODO 7: para cada fuente -> huella -> ¿ya está? omito : descargo a un directorio temporal, subo, imprimo."""
    raise NotImplementedError


if __name__ == "__main__":
    sys.exit(main())
