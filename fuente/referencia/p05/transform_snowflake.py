"""Opción B · ejecuta en Snowflake los SQL diarios y exporta el mart del día.

Uso:    uv run python transform_snowflake.py --date 2024-01-01
Lee:    sql/snowflake/02_daily.sql   (sentencias separadas por «;»; {DT} se reemplaza por el día)
Deja:   data/out/<fecha>/mart_daily_sales.csv   (lo lee report.py para reconciliar)
Conexión: usa una conexión con nombre guardada en ~/.snowflake/connections.toml (por defecto `delab`; cámbialo con
        DELAB_SNOW_CONN). Si en la Misión 02 conectaste de otra forma, adapta SOLO la función `conectar`.
Requiere haber ejecutado antes sql/snowflake/01_setup.sql.
"""
import argparse
import csv
import os
from pathlib import Path

import snowflake.connector

OUT = Path(os.environ.get("DELAB_OUT_DIR", "data/out"))
SQL_DIARIO = Path(os.environ.get("DELAB_SQL_DIARIO", "sql/snowflake/02_daily.sql"))
COLUMNAS_MART = "order_date, category, country, orders, units, revenue_cents, refunded_orders, cancelled_orders"


def conectar():
    return snowflake.connector.connect(connection_name=os.environ.get("DELAB_SNOW_CONN", "delab"))


def sentencias(texto: str) -> list:
    sin_comentarios = "\n".join(l for l in texto.splitlines() if not l.strip().startswith("--"))
    return [s.strip() for s in sin_comentarios.split(";") if s.strip()]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True, help="día a transformar, AAAA-MM-DD")
    fecha = ap.parse_args().date

    conn = conectar()
    try:
        cur = conn.cursor()
        for i, sql in enumerate(sentencias(SQL_DIARIO.read_text(encoding="utf-8").replace("{DT}", fecha)), start=1):
            cur.execute(sql)
            print(f"sentencia {i} lista")
        cur.execute(f"SELECT {COLUMNAS_MART} FROM DELAB_P05.MART.DAILY_SALES WHERE order_date = '{fecha}' ORDER BY 1, 2, 3")
        encabezados = [d[0].lower() for d in cur.description]
        (OUT / fecha).mkdir(parents=True, exist_ok=True)
        with open(OUT / fecha / "mart_daily_sales.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(encabezados)
            w.writerows(cur.fetchall())
        print(f"mart del {fecha} exportado a {OUT / fecha / 'mart_daily_sales.csv'}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
