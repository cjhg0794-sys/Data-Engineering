"""Puerta de calidad: aplica el contrato a raw/ y separa las filas buenas (curated/) de las malas (quarantine/).

Uso:    uv run python quality.py --date 2024-01-01
Lee:    raw/orders · raw/customers · raw/products (S3)
Deja:   curated/{orders,customers}/dt=<fecha>/*.parquet · curated/products/products.parquet   (solo si el lote se acepta)
        quarantine/<tabla>/dt=<fecha>/rejected.jsonl   (siempre: vacío si no hubo filas malas)
        <fecha> es el LUNES de la semana (un lote = un orders_part_NN.csv de tu Data Factory)
        reports/dt=<fecha>/quality.json  y  data/out/<fecha>/quality.json
Salida: código 0 = lote aceptado (puede haber filas en cuarentena) · código 3 = lote rechazado
Política:  problema de ESTRUCTURA (faltan columnas, archivo vacío)  → rechaza el lote.
           problema de FILA                                         → cuarentena, y si pasa del umbral → rechaza el lote.
Dinero: se guarda en CENTAVOS enteros (unit_price_cents) para no arrastrar errores de decimales.
"""
import argparse
import hashlib
import io
import json
import os
import sys
from datetime import date, timedelta
from pathlib import Path

import boto3
import polars as pl

BUCKET = os.environ["DELAB_BUCKET"]
UMBRAL = float(os.environ.get("DELAB_UMBRAL", "0.05"))      # fracción máxima de filas en cuarentena por tabla
OUT = Path(os.environ.get("DELAB_OUT_DIR", "data/out"))
TS_FMT = "%Y-%m-%dT%H:%M:%S"
FECHA_FMT = "%Y-%m-%d"
VENDOR_FMT = "%d/%m/%Y %H:%M"          # formato del proveedor (defecto date_format_mixed): se arregla, no se aparta

COLUMNAS = {
    "orders": ["order_id", "customer_id", "product_id", "order_ts", "quantity", "unit_price", "amount", "status"],
    "customers": ["customer_id", "name", "email", "country", "signup_date"],
    "products": ["product_id", "name", "category", "list_price"],
}
ESTADOS = ["paid", "shipped", "cancelled", "refunded"]

s3 = boto3.client("s3")


# ---------------------------------------------------------------------------- utilidades
def leer(key: str) -> bytes:
    return s3.get_object(Bucket=BUCKET, Key=key)["Body"].read()


def subir(key: str, data: bytes) -> None:
    s3.put_object(Bucket=BUCKET, Key=key, Body=data)       # misma clave cada vez: sobrescribe, no duplica


def a_parquet(df: pl.DataFrame) -> bytes:
    buf = io.BytesIO()
    df.write_parquet(buf)
    return buf.getvalue()


def a_ndjson(df: pl.DataFrame) -> bytes:
    return df.write_ndjson().encode("utf-8")


def nulo(c: str) -> pl.Expr:
    return pl.col(c).is_null() | (pl.col(c).str.strip_chars() == "")


def repetido(c: str) -> pl.Expr:
    """Verdadero en cada aparición de `c` DESPUÉS de la primera (usa la columna _i = posición de la fila)."""
    # TODO 1: compara la posición de cada fila (_i) con la posición MÍNIMA de su grupo (`.over(c)`).
    raise NotImplementedError


def fuera_de(c: str, valores: list) -> pl.Expr:
    return pl.col(c).is_in(valores).fill_null(False).not_()


def separar(df: pl.DataFrame, reglas: list):
    """Añade `_motivo` = nombre de la PRIMERA regla que incumple la fila (nulo = fila sana) y separa buenas de malas."""
    # TODO 2: crea la columna `_motivo` con la PRIMERA regla que incumple cada fila: pl.coalesce([...]) sobre una lista de
    #         pl.when(condición_mala).then(pl.lit(nombre)). Sin `otherwise`, la fila sana queda en nulo.
    raise NotImplementedError
    return df.filter(pl.col("_motivo").is_null()), df.filter(pl.col("_motivo").is_not_null())


def preparar(nombre: str, bruto: pl.DataFrame):
    """Revisa las columnas del contrato. Devuelve (todo como texto | None, columnas que faltan, columnas nuevas)."""
    esperadas = COLUMNAS[nombre]
    faltan = [c for c in esperadas if c not in bruto.columns]
    nuevas = [c for c in bruto.columns if c not in esperadas]
    if faltan:
        return None, faltan, nuevas
    return bruto.select([pl.col(c).cast(pl.Utf8) for c in esperadas]).with_row_index("_i"), [], nuevas


def resumen(entrada: int, buenas: int, malas, faltan: list, nuevas: list) -> dict:
    motivos = {}
    if malas is not None and not malas.is_empty():
        motivos = {m: n for m, n in malas.group_by("_motivo").agg(pl.len()).sort("_motivo").iter_rows()}
    return {"filas_entrada": entrada, "filas_validas": buenas, "filas_cuarentena": entrada - buenas,
            "motivos": motivos, "columnas_faltantes": faltan, "columnas_nuevas": nuevas}


# ---------------------------------------------------------------------------- una función por tabla
def validar_clientes(fecha: str):
    bruto = pl.read_ndjson(io.BytesIO(leer(f"raw/customers/dt={fecha}/customers.jsonl")))
    df, faltan, nuevas = preparar("customers", bruto)
    if df is None:
        return None, pl.DataFrame(), resumen(bruto.height, 0, None, faltan, nuevas)
    reglas = [
        ("cliente_id_nulo", nulo("customer_id")),
        ("cliente_duplicado", repetido("customer_id")),
        ("correo_invalido", pl.col("email").str.contains("@", literal=True).fill_null(False).not_()),
        ("pais_invalido", pl.col("country").str.contains(r"^[A-Z]{2}$").fill_null(False).not_()),
        ("alta_invalida", pl.col("signup_date").str.to_date(FECHA_FMT, strict=False).is_null()),
    ]
    buenas, malas = separar(df, reglas)
    curated = buenas.select(
        "customer_id", "name",
        # el correo no sale de raw en claro: curated solo guarda su huella (PII)
        pl.col("email").str.to_lowercase()
          .map_elements(lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest(), return_dtype=pl.Utf8).alias("email_hash"),
        "country", "signup_date",
    )
    return curated, malas.drop("_i"), resumen(df.height, buenas.height, malas, [], nuevas)


def validar_productos():
    bruto = pl.read_parquet(io.BytesIO(leer("raw/products/products.parquet")))
    df, faltan, nuevas = preparar("products", bruto)
    if df is None:
        return None, pl.DataFrame(), resumen(bruto.height, 0, None, faltan, nuevas)
    reglas = [
        ("producto_id_nulo", nulo("product_id")),
        ("producto_duplicado", repetido("product_id")),
        ("categoria_nula", nulo("category")),
        ("precio_invalido", pl.col("list_price").cast(pl.Float64, strict=False).fill_null(0) <= 0),
    ]
    buenas, malas = separar(df, reglas)
    curated = buenas.select(
        "product_id", "name", pl.col("category").str.strip_chars().str.to_lowercase().alias("category"),   # arreglo: ' Toys ' → 'toys'
        (pl.col("list_price").cast(pl.Float64) * 100).round(0).cast(pl.Int64).alias("list_price_cents"),
    )
    return curated, malas.drop("_i"), resumen(df.height, buenas.height, malas, [], nuevas)


def validar_pedidos(fecha: str, ids_clientes: list, ids_productos: list, v2: bool = False):
    bruto = pl.read_csv(io.BytesIO(leer(f"raw/orders/dt={fecha}/orders.csv")), infer_schema=False)   # todo como texto
    if v2 and "total_amount" in bruto.columns:                       # contrato v2 (schema drift): total_amount se llama ahora amount
        bruto = bruto.rename({"total_amount": "amount"})              # `channel` queda como columna nueva: se ignora y se informa
    df, faltan, nuevas = preparar("orders", bruto)
    if df is None:
        return None, pl.DataFrame(), resumen(bruto.height, 0, None, faltan, nuevas)
    df = df.with_columns(
        pl.col("quantity").cast(pl.Int64, strict=False).alias("_q"),
        pl.col("unit_price").cast(pl.Float64, strict=False).alias("_p"),
        pl.col("amount").cast(pl.Float64, strict=False).alias("_a"),
        # arreglos (la fila se queda): fecha en el formato del proveedor y estado con mayúsculas o espacios
        pl.coalesce([pl.col("order_ts").str.to_datetime(TS_FMT, strict=False),
                     pl.col("order_ts").str.to_datetime(VENDOR_FMT, strict=False)]).alias("_ts"),
        pl.col("status").str.strip_chars().str.to_lowercase().alias("_st"),
    )
    dia = date.fromisoformat(fecha)          # lunes de la semana del lote
    fin = dia + timedelta(days=6)
    reglas = [
        ("pedido_id_nulo", nulo("order_id")),
        ("pedido_duplicado", repetido("order_id")),
        ("cliente_nulo", nulo("customer_id")),
        ("cliente_huerfano", fuera_de("customer_id", ids_clientes)),
        ("producto_nulo", nulo("product_id")),
        ("producto_huerfano", fuera_de("product_id", ids_productos)),
        ("cantidad_invalida", pl.col("_q").is_null() | (pl.col("_q") < 1)),
        ("precio_invalido", pl.col("_p").is_null() | (pl.col("_p") <= 0)),
        ("fecha_invalida", pl.col("_ts").is_null()),
        ("fecha_fuera_de_rango", (pl.col("_ts").dt.date() < pl.lit(dia)) | (pl.col("_ts").dt.date() > pl.lit(fin))),
        # TODO 3: dos reglas del importe (usa _a = importe como número, _q = cantidad, _p = precio unitario):
        ("importe_invalido", ___),    # no se pudo leer como número, o es menor o igual que 0
        ("importe_no_cuadra", ___),   # el importe en centavos no es cantidad × precio unitario en centavos (redondea con .round(0))
        ("estado_invalido", fuera_de("_st", ESTADOS)),
    ]
    buenas, malas = separar(df, reglas)
    curated = buenas.select(
        "order_id", "customer_id", "product_id",
        pl.col("_q").alias("quantity"),
        (pl.col("_p") * 100).round(0).cast(pl.Int64).alias("unit_price_cents"),
        pl.col("_ts").dt.strftime(TS_FMT).alias("order_ts"),
        pl.col("_ts").dt.strftime(FECHA_FMT).alias("order_date"),
        pl.col("_st").alias("status"),
        (pl.col("_a") * 100).round(0).cast(pl.Int64).alias("amount_cents"),
    )
    cuarentena = malas.select([*COLUMNAS["orders"], "_motivo"])
    r = resumen(df.height, buenas.height, malas, [], nuevas)
    r["corregidas"] = {"date_format_mixed": buenas.filter(pl.col("order_ts").str.contains("/", literal=True)).height,
                       "status_dirty": buenas.filter(pl.col("status") != pl.col("_st")).height}
    r["importe_total_centavos"] = int(curated["amount_cents"].sum())
    return curated, cuarentena, r


# ---------------------------------------------------------------------------- orquestación del script
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True, help="lunes de la semana a validar, AAAA-MM-DD")
    ap.add_argument("--contrato-v2", action="store_true", help="acepta total_amount como amount (schema drift ya acordado)")
    args = ap.parse_args()
    fecha = args.date

    cli_ok, cli_mal, r_cli = validar_clientes(fecha)
    prod_ok, prod_mal, r_prod = validar_productos()
    # una fila apartada sigue EXISTIENDO: sus pedidos no son huérfanos, así que contamos todos los ids que llegaron
    ids_cli = (cli_ok["customer_id"].to_list() + cli_mal["customer_id"].drop_nulls().to_list()) if cli_ok is not None else []
    ids_prod = (prod_ok["product_id"].to_list() + prod_mal["product_id"].drop_nulls().to_list()) if prod_ok is not None else []
    ped_ok, ped_mal, r_ped = validar_pedidos(fecha, ids_cli, ids_prod, args.contrato_v2)
    informe = {"fecha": fecha, "umbral": UMBRAL, "tablas": {"customers": r_cli, "products": r_prod, "orders": r_ped}, "motivo_rechazo": []}

    for nombre, t in informe["tablas"].items():
        if t["columnas_faltantes"]:
            informe["motivo_rechazo"].append(f"{nombre}: faltan columnas {t['columnas_faltantes']} (¿cambió el esquema?)")
        elif t["filas_entrada"] == 0:
            informe["motivo_rechazo"].append(f"{nombre}: el archivo llegó vacío")
        # TODO 4: añade aquí otra rama `elif`: si filas_cuarentena / filas_entrada supera UMBRAL, agrega un motivo legible
        #         (por ejemplo, con el porcentaje). La división es segura: el archivo vacío ya lo cubre la rama de arriba.
    rechazado = bool(informe["motivo_rechazo"])
    informe["estado"] = "rechazado" if rechazado else "aceptado"

    # la evidencia se guarda SIEMPRE; el curated solo si el lote se acepta
    for nombre, malas in (("customers", cli_mal), ("products", prod_mal), ("orders", ped_mal)):
        subir(f"quarantine/{nombre}/dt={fecha}/rejected.jsonl", a_ndjson(malas))
    if not rechazado:
        subir(f"curated/orders/dt={fecha}/orders.parquet", a_parquet(ped_ok))
        subir(f"curated/customers/dt={fecha}/customers.parquet", a_parquet(cli_ok))
        subir("curated/products/products.parquet", a_parquet(prod_ok))

    texto = json.dumps(informe, ensure_ascii=False, indent=2, sort_keys=True)
    (OUT / fecha).mkdir(parents=True, exist_ok=True)
    (OUT / fecha / "quality.json").write_text(texto, encoding="utf-8")
    subir(f"reports/dt={fecha}/quality.json", texto.encode("utf-8"))
    print(texto)
    sys.exit(3 if rechazado else 0)


if __name__ == "__main__":
    main()
