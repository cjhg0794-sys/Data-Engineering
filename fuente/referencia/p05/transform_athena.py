"""Opción A · ejecuta en Athena los SQL diarios y exporta el mart del día.

Uso:    uv run python transform_athena.py --date 2024-01-01
Lee:    sql/athena/02_daily.sql   (sentencias separadas por «;»; {DT} se reemplaza por el día)
Deja:   data/out/<fecha>/mart_daily_sales.csv   (lo lee report.py para reconciliar)
Requiere haber ejecutado antes sql/athena/01_setup.sql y tener el workgroup `delab-p05` (o DELAB_ATHENA_WG).
"""
import argparse
import csv
import os
import time
from pathlib import Path

import boto3

WORKGROUP = os.environ.get("DELAB_ATHENA_WG", "delab-p05")
OUT = Path(os.environ.get("DELAB_OUT_DIR", "data/out"))
SQL_DIARIO = Path(os.environ.get("DELAB_SQL_DIARIO", "sql/athena/02_daily.sql"))
COLUMNAS_MART = "order_date, category, country, orders, units, revenue_cents, refunded_orders, cancelled_orders"

athena = boto3.client("athena")


def correr(sql: str) -> str:
    """Lanza una consulta, espera a que termine y devuelve su id. Si falla, lanza un error con el motivo de Athena."""
    qid = athena.start_query_execution(QueryString=sql, WorkGroup=WORKGROUP)["QueryExecutionId"]
    while True:
        estado = athena.get_query_execution(QueryExecutionId=qid)["QueryExecution"]["Status"]
        if estado["State"] in ("SUCCEEDED", "FAILED", "CANCELLED"):
            break
        time.sleep(1.0)
    if estado["State"] != "SUCCEEDED":
        raise RuntimeError(f"Athena {estado['State']}: {estado.get('StateChangeReason', '')}\n--- sentencia ---\n{sql[:400]}")
    return qid


def filas(qid: str) -> list:
    """Todas las filas del resultado (la primera trae los encabezados)."""
    salida = []
    for pagina in athena.get_paginator("get_query_results").paginate(QueryExecutionId=qid):
        for fila in pagina["ResultSet"]["Rows"]:
            salida.append([celda.get("VarCharValue", "") for celda in fila["Data"]])
    return salida


def sentencias(texto: str) -> list:
    sin_comentarios = "\n".join(l for l in texto.splitlines() if not l.strip().startswith("--"))
    return [s.strip() for s in sin_comentarios.split(";") if s.strip()]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True, help="día a transformar, AAAA-MM-DD")
    fecha = ap.parse_args().date

    for i, sql in enumerate(sentencias(SQL_DIARIO.read_text(encoding="utf-8").replace("{DT}", fecha)), start=1):
        correr(sql)
        print(f"sentencia {i} lista")

    qid = correr(f"SELECT {COLUMNAS_MART} FROM delab_p05.mart_daily_sales WHERE order_date = DATE '{fecha}' ORDER BY 1, 2, 3")
    (OUT / fecha).mkdir(parents=True, exist_ok=True)
    with open(OUT / fecha / "mart_daily_sales.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(filas(qid))
    print(f"mart del {fecha} exportado a {OUT / fecha / 'mart_daily_sales.csv'}")


if __name__ == "__main__":
    main()
