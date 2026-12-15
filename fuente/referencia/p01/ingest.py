"""Ingesta idempotente de Taxi City -> S3 (capa raw).

Uso:
    export DELAB_BUCKET=mi-bucket AWS_PROFILE=delab-p01
    uv run python ingest.py --months 2024-01 2024-02 2024-03

Idea central: correr el script dos veces deja el bucket exactamente igual.
La "huella" de cada fuente (ETag o tamaño + fecha) se guarda como metadato del
objeto en S3; si la huella no cambió, no se descarga ni se vuelve a subir.
"""
from __future__ import annotations

import argparse
import os
import random
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

import boto3
import requests
from botocore.exceptions import ClientError
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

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
    out = []
    for ym in months:
        year, month = ym.split("-")
        out.append(Source(
            f"tlc {ym}", TLC_URL.format(ym=ym),
            f"raw/tlc_trips/year={year}/month={month}/yellow_tripdata_{ym}.parquet",
        ))
    out.append(Source("zonas", ZONES_URL, "raw/taxi_zones/taxi_zone_lookup.csv"))
    out.append(Source("clima", WEATHER_URL, "raw/weather/open_meteo_nyc_2024-01-01_2024-03-31.json"))
    return out


def http_session() -> requests.Session:
    """Sesión HTTP con reintentos y espera creciente para 429 y errores 5xx."""
    retry = Retry(
        total=5, connect=5, read=5, backoff_factor=1.0,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset({"GET", "HEAD"}),
        respect_retry_after_header=True,
    )
    s = requests.Session()
    adapter = HTTPAdapter(max_retries=retry)
    s.mount("https://", adapter)
    s.mount("http://", adapter)
    s.headers["User-Agent"] = "delab-learning/1.0"
    return s


def remote_fingerprint(http: requests.Session, url: str) -> tuple[int | None, str]:
    """HEAD a la fuente -> (tamaño en bytes o None, huella para detectar republicaciones)."""
    r = http.head(url, allow_redirects=True, timeout=(10, 30))
    r.raise_for_status()
    size = int(r.headers["Content-Length"]) if "Content-Length" in r.headers else None
    etag = r.headers.get("ETag", "").strip('"')
    last_modified = r.headers.get("Last-Modified", "")
    if etag:
        return size, etag
    if last_modified or size is not None:
        return size, f"{size}-{last_modified}"
    return size, f"static:{url}"  # API sin cabeceras útiles: la URL identifica el dato (archivo inmutable)


def already_ingested(s3, bucket: str, key: str, fingerprint: str) -> bool:
    """¿Ya existe el objeto en S3 con la misma huella de la fuente?"""
    try:
        head = s3.head_object(Bucket=bucket, Key=key)
    except ClientError as e:
        if e.response["Error"]["Code"] in ("404", "NoSuchKey", "NotFound"):
            return False
        raise  # 403 = falta permiso (NO es "no existe"); 5xx = problema del servicio
    return head.get("Metadata", {}).get("source-fingerprint") == fingerprint


def download(http: requests.Session, url: str, dest: Path, expected_size: int | None, attempts: int = 4) -> int:
    """Descarga en streaming; valida el tamaño; reintenta con backoff exponencial + jitter."""
    last_err: Exception | None = None
    for n in range(1, attempts + 1):
        try:
            with http.get(url, stream=True, timeout=(10, 60)) as r:
                r.raise_for_status()
                with open(dest, "wb") as f:
                    for chunk in r.iter_content(chunk_size=1024 * 1024):
                        f.write(chunk)
            size = os.path.getsize(dest)
            if expected_size is not None and size != expected_size:
                raise OSError(f"tamaño {size} distinto del esperado {expected_size}")
            return size
        except (requests.RequestException, OSError) as e:
            last_err = e
            wait = min(60.0, 2.0 ** n) + random.random()
            print(f"  intento {n}/{attempts} falló: {e}. Reintento en {wait:.1f}s", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError(f"No pude descargar {url}: {last_err}")


def upload(s3, bucket: str, path: Path, key: str, fingerprint: str) -> None:
    """Sube el archivo; el objeto solo aparece en S3 cuando la subida termina completa."""
    s3.upload_file(
        str(path), bucket, key,
        ExtraArgs={"Metadata": {"source-fingerprint": fingerprint}, "ServerSideEncryption": "AES256"},
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--months", nargs="+", default=["2024-01", "2024-02", "2024-03"])
    ap.add_argument("--dry-run", action="store_true", help="solo muestra qué haría")
    args = ap.parse_args(argv)

    bucket = os.environ.get("DELAB_BUCKET")
    if not bucket:
        sys.exit("Falta la variable de entorno DELAB_BUCKET (el nombre de tu bucket).")
    s3 = boto3.Session().client("s3")  # toma AWS_PROFILE del entorno: sin llaves en el código
    http = http_session()

    resumen = []
    with tempfile.TemporaryDirectory() as tmp:
        for src in build_sources(args.months):
            size, fp = remote_fingerprint(http, src.url)
            if already_ingested(s3, bucket, src.key, fp):
                print(f"= {src.name}: ya estaba con la misma huella; omito")
                resumen.append((src.name, "omitido", size))
                continue
            if args.dry_run:
                print(f"+ {src.name}: se subiría a s3://{bucket}/{src.key}")
                resumen.append((src.name, "pendiente", size))
                continue
            local = Path(tmp) / Path(src.key).name
            got = download(http, src.url, local, size)
            upload(s3, bucket, local, src.key, fp)
            local.unlink()
            print(f"+ {src.name}: {got:,} bytes -> s3://{bucket}/{src.key}")
            resumen.append((src.name, "subido", got))

    print("\nResumen")
    for name, estado, size in resumen:
        print(f"  {name:<14} {estado:<10} {size if size is not None else '-'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
