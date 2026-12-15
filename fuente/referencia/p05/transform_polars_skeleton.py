"""Opción C · transforma con Python (Polars) y deja el mart del día.

Uso:    uv run python transform_polars.py --date 2024-01-01
Lee:    curated/orders/dt=<fecha> · curated/customers/dt=<fecha> · curated/products   (S3, Parquet)
Deja:   mart/daily_sales/dt=<fecha>/daily_sales.parquet   (S3)
        data/out/<fecha>/mart_daily_sales.csv             (lo lee report.py para reconciliar)
Regla:  el ingreso solo cuenta pedidos `paid` y `shipped`; `refunded` y `cancelled` se cuentan aparte.
"""
import argparse
import io
import os
from pathlib import Path

import boto3
import polars as pl

BUCKET = os.environ["DELAB_BUCKET"]
OUT = Path(os.environ.get("DELAB_OUT_DIR", "data/out"))
CON_INGRESO = ["paid", "shipped"]

s3 = boto3.client("s3")


def leer_parquet(key: str) -> pl.DataFrame:
    return pl.read_parquet(io.BytesIO(s3.get_object(Bucket=BUCKET, Key=key)["Body"].read()))


def construir_mart(pedidos: pl.DataFrame, clientes: pl.DataFrame, productos: pl.DataFrame) -> pl.DataFrame:
    # TODO 1: añade la columna revenue_cents = quantity * unit_price_cents (with_columns).
    hechos = ___
    # TODO 2: une `hechos` con productos (para traer `category`) y con clientes (para traer `country`). Dos `join` por la izquierda (how="left") y luego rellena con "desconocido" las categorías/países nulos
    #         (un cliente o producto apartado a cuarentena no puede borrar sus pedidos del mart).
    unido = ___
    # TODO 3: agrupa por order_date, category y country y calcula, por grupo:
    #   orders (todas las filas) · units y revenue_cents (solo status en CON_INGRESO) · refunded_orders · cancelled_orders
    #   Pista: pl.when(condición).then(valor).otherwise(0).sum()
    mart = ___
    return mart.sort("order_date", "category", "country")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True, help="día a transformar, AAAA-MM-DD")
    fecha = ap.parse_args().date

    pedidos = leer_parquet(f"curated/orders/dt={fecha}/orders.parquet")
    clientes = leer_parquet(f"curated/customers/dt={fecha}/customers.parquet")
    productos = leer_parquet("curated/products/products.parquet")
    mart = construir_mart(pedidos, clientes, productos)

    buf = io.BytesIO()
    mart.write_parquet(buf)
    s3.put_object(Bucket=BUCKET, Key=f"mart/daily_sales/dt={fecha}/daily_sales.parquet", Body=buf.getvalue())
    (OUT / fecha).mkdir(parents=True, exist_ok=True)
    mart.write_csv(OUT / fecha / "mart_daily_sales.csv")
    print(f"mart del {fecha}: {mart.height} filas · ingreso {mart['revenue_cents'].sum() / 100:,.2f}")


if __name__ == "__main__":
    main()
