"""Comprueba lo que hay en S3 bajo un prefijo y compara los tamaños con los conocidos de la Misión 01.

Uso (desde misiones/p01, con DELAB_BUCKET y AWS_PROFILE definidos):
    uv run python ../p03/verificar_raw.py --prefijo raw/tlc_trips/
Termina con código 1 si algún archivo conocido no tiene el tamaño esperado.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import boto3

TAMANOS = {                                  # bytes de cada archivo de la TLC (los mismos de la Misión 01)
    "yellow_tripdata_2024-01.parquet": 49_961_641,
    "yellow_tripdata_2024-02.parquet": 50_349_284,
    "yellow_tripdata_2024-03.parquet": 60_078_280,
}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--prefijo", default="raw/tlc_trips/")
    args = ap.parse_args()

    bucket = os.environ.get("DELAB_BUCKET")
    if not bucket:
        sys.exit("Falta la variable de entorno DELAB_BUCKET.")
    s3 = boto3.Session().client("s3")        # toma AWS_PROFILE del entorno

    encontrados: dict[str, int] = {}
    for pagina in s3.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=args.prefijo):
        for obj in pagina.get("Contents", []):
            encontrados[obj["Key"].rsplit("/", 1)[-1]] = obj["Size"]

    problemas = [
        f"{nombre}: esperaba {esperado:,} bytes y hay {encontrados[nombre]:,}"
        for nombre, esperado in TAMANOS.items()
        if nombre in encontrados and encontrados[nombre] != esperado
    ]
    resumen = {
        "archivos": len(encontrados),
        "meses_conocidos": sorted(n for n in encontrados if n in TAMANOS),
        "problemas": problemas,
    }
    print(json.dumps(resumen, ensure_ascii=False))
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
