"""Ingesta semanal del e-commerce hacia S3 raw/ (idempotente y con reintentos).

Un LOTE = una semana = un archivo orders_part_NN.csv de tu Data Factory. `--date` es el lunes de esa semana.
Uso:   uv run python ingest_ecommerce.py --date 2024-01-01 [--dry-run]
Lee:   data/raw/orders/orders_part_NN.csv · data/raw/products/products.parquet · la API local de clientes (customers_page_NNN.json)
Deja:  raw/orders/dt=<fecha>/orders.csv
       raw/customers/dt=<fecha>/customers.jsonl      (un cliente por línea)
       raw/products/products.parquet
Regla: correrlo dos veces deja el bucket exactamente igual.
"""
import argparse
import hashlib
import json
import os
import sys
from datetime import date
from pathlib import Path

import boto3
import requests
from botocore.exceptions import ClientError
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BUCKET = os.environ["DELAB_BUCKET"]
ECOM = Path(os.environ.get("DELAB_ECOM_DIR", "data/raw"))
INICIO = date.fromisoformat(os.environ.get("DELAB_START", "2024-01-01"))   # el --start de tu Data Factory
API = os.environ.get("DELAB_API", "http://127.0.0.1:8000")
MAX_PAGINAS = 1000          # freno de seguridad: una API mal hecha podría anunciar páginas sin fin

s3 = boto3.client("s3")     # usa el perfil de AWS_PROFILE (el rol de mínimo privilegio)


def http_session() -> requests.Session:
    retry = Retry(total=5, backoff_factor=1.0, status_forcelist=(429, 500, 502, 503, 504),
                  allowed_methods=frozenset({"GET", "HEAD"}), respect_retry_after_header=True)
    s = requests.Session()
    s.mount("http://", HTTPAdapter(max_retries=retry))
    s.mount("https://", HTTPAdapter(max_retries=retry))
    return s


def huella(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def ya_esta(key: str, sha: str) -> bool:
    """True si el objeto existe y su huella guardada coincide con la del contenido que traemos."""
    try:
        head = s3.head_object(Bucket=BUCKET, Key=key)
    except ClientError as e:
        if e.response["Error"]["Code"] in ("404", "NoSuchKey", "NotFound"):
            return False
        raise                                   # 403, 5xx…: que se vea
    return head.get("Metadata", {}).get("source-sha256") == sha


def subir_si_cambio(key: str, data: bytes, dry_run: bool) -> str:
    sha = huella(data)
    if ya_esta(key, sha):
        return "omitido"
    if dry_run:
        return "subiría"
    s3.put_object(Bucket=BUCKET, Key=key, Body=data, Metadata={"source-sha256": sha})
    return "subido"


def traer_clientes(http: requests.Session) -> bytes:
    """Pide customers_page_001.json, 002, … hasta la última (`pages` lo dice la propia API) y devuelve JSON Lines."""
    pagina, total_paginas = 1, 1
    lineas, paginas = [], 0
    while pagina <= total_paginas:
        r = http.get(f"{API}/customers_page_{pagina:03d}.json", timeout=(5, 30))
        r.raise_for_status()
        cuerpo = r.json()
        total_paginas = cuerpo["pages"]
        for item in cuerpo["data"]:
            lineas.append(json.dumps(item, ensure_ascii=False, sort_keys=True))   # sort_keys: mismos bytes cada vez
        pagina += 1
        paginas += 1
        if paginas > MAX_PAGINAS:
            raise RuntimeError("la API anuncia demasiadas páginas: ¿`pages` mal calculado?")
    print(f"  clientes: {len(lineas):,} en {paginas} página(s)")
    return ("\n".join(lineas) + "\n").encode("utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True, help="lunes de la semana a ingerir, AAAA-MM-DD")
    ap.add_argument("--dry-run", action="store_true", help="solo muestra qué haría")
    a = ap.parse_args()
    fecha = a.date

    parte = (date.fromisoformat(fecha) - INICIO).days // 7 + 1
    if parte < 1 or (date.fromisoformat(fecha) - INICIO).days % 7:
        sys.exit(f"{fecha} no es el inicio de una semana de tu Data Factory (empieza el {INICIO}, cada 7 días)")
    orders, products = ECOM / "orders" / f"orders_part_{parte:02d}.csv", ECOM / "products" / "products.parquet"
    for p in (orders, products):
        if not p.exists():
            sys.exit(f"Falta {p}: ¿generaste los datos con tu Data Factory?")

    trabajos = [
        (f"raw/orders/dt={fecha}/orders.csv", orders.read_bytes()),
        (f"raw/customers/dt={fecha}/customers.jsonl", traer_clientes(http_session())),
        ("raw/products/products.parquet", products.read_bytes()),
    ]
    for key, data in trabajos:
        print(f"{subir_si_cambio(key, data, a.dry_run):9s} s3://{BUCKET}/{key} ({len(data):,} bytes)")


if __name__ == "__main__":
    main()
