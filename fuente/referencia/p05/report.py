"""Reconcilia el mart contra el curated (recalculado aparte, en Python) y publica el reporte de la semana.

Uso:    uv run python report.py --date 2024-01-01
Lee:    data/out/<fecha>/mart_daily_sales.csv  (lo deja tu motor de transformación)
        data/out/<fecha>/quality.json          (lo deja quality.py)
        curated/orders/dt=<fecha>              (S3)
Deja:   data/out/<fecha>/reporte.md  y  reports/dt=<fecha>/reporte.md  (S3)
Salida: código 0 = todas las cuentas cuadran · código 3 = algo NO cuadra (no se publica como bueno)
El reporte no lleva horas dentro: así correrlo dos veces produce los mismos bytes. La hora de publicación es la
fecha de modificación del objeto en S3 (con eso mides tu SLA).
"""
import argparse
import io
import json
import os
import sys
from pathlib import Path

import boto3
import polars as pl

BUCKET = os.environ["DELAB_BUCKET"]
OUT = Path(os.environ.get("DELAB_OUT_DIR", "data/out"))
CON_INGRESO = ["paid", "shipped"]

s3 = boto3.client("s3")


def usd(centavos: int) -> str:
    return f"{centavos / 100:,.2f}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True, help="AAAA-MM-DD")
    fecha = ap.parse_args().date

    mart = pl.read_csv(OUT / fecha / "mart_daily_sales.csv")
    calidad = json.loads((OUT / fecha / "quality.json").read_text(encoding="utf-8"))
    cuerpo = s3.get_object(Bucket=BUCKET, Key=f"curated/orders/dt={fecha}/orders.parquet")["Body"].read()
    pedidos = pl.read_parquet(io.BytesIO(cuerpo))

    def total(col: str) -> int:
        return int(mart[col].sum()) if mart.height else 0

    # la "verdad" se recalcula SIN pasar por el motor que construyó el mart
    ingreso_esperado = int(pedidos.filter(pl.col("status").is_in(CON_INGRESO))
                           .select((pl.col("quantity") * pl.col("unit_price_cents")).sum()).item() or 0)
    t = calidad["tablas"]["orders"]
    cuentas = [
        ("Ingreso del mart = ingreso recalculado desde curated (centavos)", total("revenue_cents"), ingreso_esperado),
        ("Pedidos del mart = filas de curated", total("orders"), pedidos.height),
        ("Reembolsados del mart = reembolsados de curated", total("refunded_orders"), pedidos.filter(pl.col("status") == "refunded").height),
        ("Filas válidas según calidad = filas de curated", t["filas_validas"], pedidos.height),
        ("Entrada = válidas + cuarentena (pedidos)", t["filas_entrada"], t["filas_validas"] + t["filas_cuarentena"]),
        ("Importe de calidad = suma de cantidad × precio de curated (todos los estados, centavos)", t["importe_total_centavos"],
         int(pedidos.select((pl.col("quantity") * pl.col("unit_price_cents")).sum()).item() or 0)),
    ]
    cuadra = all(obtenido == esperado for _, obtenido, esperado in cuentas)

    por_categoria = (mart.group_by("category").agg(pl.col("orders").sum(), pl.col("revenue_cents").sum())
                     .sort("revenue_cents", descending=True)) if mart.height else mart
    lineas = [
        f"# Reporte semanal · semana del {fecha}", "",
        f"- **Ingreso:** {usd(total('revenue_cents'))} USD (pedidos pagados y enviados)",
        f"- **Pedidos:** {total('orders')} · **reembolsados:** {total('refunded_orders')} · **cancelados:** {total('cancelled_orders')}", "",
        "## Ingreso por categoría", "", "| Categoría | Pedidos | Ingreso (USD) |", "|---|---:|---:|",
        *[f"| {c} | {n} | {usd(r)} |" for c, n, r in por_categoria.iter_rows()], "",
        "## Calidad del lote", "",
        f"- Pedidos recibidos: {t['filas_entrada']} · válidos: {t['filas_validas']} · en cuarentena: {t['filas_cuarentena']}",
        *[f"- {motivo}: {n}" for motivo, n in sorted(t["motivos"].items())], "",
        "## Reconciliación", "",
        *[f"- {'✔' if o == e else '✘'} {nombre}: {o} vs {e}" for nombre, o, e in cuentas], "",
    ]
    texto = "\n".join(lineas)
    (OUT / fecha).mkdir(parents=True, exist_ok=True)
    (OUT / fecha / "reporte.md").write_text(texto, encoding="utf-8")
    if cuadra:
        s3.put_object(Bucket=BUCKET, Key=f"reports/dt={fecha}/reporte.md", Body=texto.encode("utf-8"))
    print(texto)
    sys.exit(0 if cuadra else 3)


if __name__ == "__main__":
    main()
