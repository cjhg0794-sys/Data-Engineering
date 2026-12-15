"""Data Factory v1 · datos sintéticos de e-commerce con defectos controlados (ESQUELETO).

Uso (desde ~/de-lab/misiones/pNN, con un entorno que tenga pyarrow):
    uv run python ../../factory/delab_factory.py generate --out data/raw
    uv run python ../../factory/delab_factory.py generate --out data/clean --defects none

CONTRATO (lo que las demás misiones pueden dar por hecho):
  1. Determinista: misma semilla + mismos parámetros = mismos datos y la misma huella (fingerprint).
  2. Una fila, un defecto como máximo: los defectos no se pisan entre sí.
  3. Escribe MANIFEST.json con la respuesta correcta (qué defectos, cuántos y en qué filas).
  4. Archivos de salida dentro de --out:
       orders/orders_part_01.csv ...       una parte por semana
       customers/customers_page_001.json   500 clientes por página, como una API
       products/products.parquet
       MANIFEST.json

Tu trabajo: completa los 8 TODO. Todo lo demás ya viene hecho: léelo, es parte de lo que aprendes.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import random
import shutil
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

FACTORY_VERSION = "1.0"

ORDER_COLS = ["order_id", "customer_id", "product_id", "order_ts", "quantity", "unit_price", "amount", "status"]
DRIFT_COLS = ["order_id", "customer_id", "product_id", "order_ts", "channel", "quantity", "unit_price", "total_amount", "status"]
STATUSES = ["paid", "shipped", "cancelled", "refunded"]
STATUS_WEIGHTS = [70, 15, 10, 5]
CATEGORIES = ["electronics", "home", "toys", "books", "sports", "beauty"]
COUNTRIES = ["CO", "MX", "AR", "CL", "PE", "ES", "US"]
CHANNELS = ["web", "app", "store"]
PAGE_SIZE = 500
DAYS_PER_PART = 7
TS_FMT = "%Y-%m-%dT%H:%M:%S"
VENDOR_FMT = "%d/%m/%Y %H:%M"

# defecto -> (tabla, tipo). Tipos:
#   bad     la fila no se puede salvar: se aparta
#   fixable la fila se arregla (normalizar) y se queda
#   added   el defecto AÑADE filas repetidas al archivo
#   file    afecta a un archivo entero (esquema)
DEFECTS = {
    "dup_exact": ("orders", "added"),
    "dup_near": ("orders", "added"),
    "null_customer_id": ("orders", "bad"),
    "null_product_id": ("orders", "bad"),
    "date_impossible": ("orders", "bad"),
    "date_out_of_range": ("orders", "bad"),
    "date_format_mixed": ("orders", "fixable"),
    "amount_text": ("orders", "bad"),
    "amount_negative": ("orders", "bad"),
    "amount_mismatch": ("orders", "bad"),
    "status_dirty": ("orders", "fixable"),
    "orphan_customer": ("orders", "bad"),
    "orphan_product": ("orders", "bad"),
    "schema_drift": ("orders", "file"),
    "cust_dup_id": ("customers", "added"),
    "cust_null_email": ("customers", "bad"),
    "prod_category_dirty": ("products", "fixable"),
    "prod_bad_price": ("products", "bad"),
}
# orden fijo = resultado reproducible
ORDER_ROW_DEFECTS = [n for n, (t, k) in DEFECTS.items() if t == "orders" and k != "file"]


# ----------------------------------------------------------------------------- utilidades
def money(cents: int) -> str:
    """Centavos enteros -> texto con dos decimales ('1250' -> '12.50'). Nunca usamos float para dinero."""
    sign = "-" if cents < 0 else ""
    c = abs(cents)
    return f"{sign}{c // 100}.{c % 100:02d}"


def rng_for(seed: int, name: str) -> random.Random:
    """TODO 1: un generador aleatorio PROPIO por tabla, derivado de la semilla y del nombre.
    Así, cambiar el número de pedidos no cambia los productos. Devuelve un random.Random."""
    raise NotImplementedError


class Picker:
    """Reparte posiciones distintas de una lista: nadie recibe dos defectos."""

    def __init__(self, rng: random.Random, n: int):
        self.order = list(range(n))
        rng.shuffle(self.order)          # las posiciones, en un orden al azar (pero reproducible)
        self.pos = 0

    def take(self, k: int) -> list[int]:
        """TODO 2: entrega las k siguientes posiciones sin repetir ninguna ya entregada, ORDENADAS de menor a mayor.
        Si ya no quedan k, para con un mensaje claro: raise SystemExit("...")."""
        raise NotImplementedError


# ----------------------------------------------------------------------------- datos limpios
def make_products(rng, n):
    rows = []
    for i in range(1, n + 1):
        cat = rng.choice(CATEGORIES)
        rows.append({"product_id": f"P{i:04d}", "name": f"{cat.capitalize()} {i:04d}", "category": cat,
                     "price_cents": rng.randint(300, 40000)})
    return rows


def make_customers(rng, n, start: date):
    rows = []
    for i in range(1, n + 1):
        signup = start - timedelta(days=rng.randint(1, 900))
        rows.append({"customer_id": f"C{i:05d}", "name": f"Cliente {i:05d}", "email": f"cliente{i:05d}@example.com",
                     "country": rng.choice(COUNTRIES), "signup_date": signup.isoformat()})
    return rows


def make_orders(rng, n, start: date, days: int, n_customers: int, products):
    """Pedidos limpios, ordenados por fecha. Devuelve (filas, centavos de cada pedido)."""
    base = datetime(start.year, start.month, start.day)
    raw = []
    for _ in range(n):
        day = rng.randrange(days)
        hour = rng.randint(0, 22)          # nunca 23 h: así un +5 min no cruza de día
        minute = rng.randint(0, 59)
        second = rng.randint(0, 59)
        ts = base + timedelta(days=day, hours=hour, minutes=minute, seconds=second)
        prod = rng.choice(products)
        qty = rng.choices([1, 2, 3, 4, 5], weights=[50, 25, 12, 8, 5])[0]
        status = rng.choices(STATUSES, weights=STATUS_WEIGHTS)[0]
        cust = rng.randint(1, n_customers)
        raw.append((ts, day, f"C{cust:05d}", prod["product_id"], qty, prod["price_cents"], status))
    raw.sort(key=lambda r: r[0])           # el orden de llegada = el orden del reloj
    rows, cents = [], []
    for k, (ts, day, cust, prod_id, qty, price, status) in enumerate(raw, start=1):
        total = qty * price
        rows.append({"order_id": f"O{k:07d}", "customer_id": cust, "product_id": prod_id,
                     "order_ts": ts.strftime(TS_FMT), "quantity": str(qty), "unit_price": money(price),
                     "amount": money(total), "status": status, "_part": day // DAYS_PER_PART})
        cents.append(total)
    return rows, cents


# ----------------------------------------------------------------------------- inyectores de defectos
# Cada inyector recibe: rows (la lista de pedidos), idx (las posiciones elegidas), rng y ctx
# (ctx["days"], ctx["start"], ctx["cents"][i] = centavos del pedido i). Modifica rows[i][campo] EN SU LUGAR.
# Los valores de rows son TEXTO, tal como se escribirán en el CSV.
def inj_null_customer_id(rows, idx, rng, ctx):
    for i in idx:
        rows[i]["customer_id"] = ""


def inj_null_product_id(rows, idx, rng, ctx):
    for i in idx:
        rows[i]["product_id"] = ""


def inj_date_impossible(rows, idx, rng, ctx):
    """TODO 3: fechas que NO existen. Reparte tres clases entre las filas elegidas (por turnos):
    30 de febrero · mes 13 · hora 25.  Ejemplo del formato: '2024-01-15T13:45:09' (rows[i]['order_ts'])."""
    raise NotImplementedError


def inj_date_out_of_range(rows, idx, rng, ctx):
    """TODO 4: fechas VÁLIDAS pero fuera de la ventana de carga: unas ANTES de ctx['start'] y otras DESPUÉS del
    último día (ctx['days'] días). Mueve cada fecha ctx['days'] + (30 a 300 días al azar), alternando atrás y adelante."""
    raise NotImplementedError


def inj_date_format_mixed(rows, idx, rng, ctx):
    """El formato DD/MM/AAAA HH:MM que usa un proveedor. Se puede arreglar (pierde los segundos)."""
    for i in idx:
        dt = datetime.strptime(rows[i]["order_ts"], TS_FMT)
        rows[i]["order_ts"] = dt.strftime(VENDOR_FMT)


def inj_amount_text(rows, idx, rng, ctx):
    """TODO 5a: el importe llega como texto que NO es un número: '12.50 USD', 'N/A' o '$12.50' (por turnos)."""
    raise NotImplementedError


def inj_amount_negative(rows, idx, rng, ctx):
    """TODO 5b: el importe llega NEGATIVO ('-25.50'). Las demás columnas no cambian."""
    raise NotImplementedError


def inj_amount_mismatch(rows, idx, rng, ctx):
    """TODO 6: el importe NO es cantidad × precio unitario: súmale al original entre 1 y 5000 centavos.
    Usa ctx['cents'][i] (el original, en centavos) y money(). Debe quedar positivo y distinto."""
    raise NotImplementedError


def inj_status_dirty(rows, idx, rng, ctx):
    for n, i in enumerate(idx):
        s = rows[i]["status"]
        rows[i]["status"] = [s.upper(), f" {s}", f"{s.capitalize()} "][n % 3]


def inj_orphan_customer(rows, idx, rng, ctx):
    for n, i in enumerate(idx):
        rows[i]["customer_id"] = f"C{90000 + n:05d}"


def inj_orphan_product(rows, idx, rng, ctx):
    for n, i in enumerate(idx):
        rows[i]["product_id"] = f"P{9000 + n % 900:04d}"


INJECTORS = {
    "null_customer_id": inj_null_customer_id,
    "null_product_id": inj_null_product_id,
    "date_impossible": inj_date_impossible,
    "date_out_of_range": inj_date_out_of_range,
    "date_format_mixed": inj_date_format_mixed,
    "amount_text": inj_amount_text,
    "amount_negative": inj_amount_negative,
    "amount_mismatch": inj_amount_mismatch,
    "status_dirty": inj_status_dirty,
    "orphan_customer": inj_orphan_customer,
    "orphan_product": inj_orphan_product,
}


def inject_orders(rows, rng, selected, k, ctx):
    """Devuelve (order_id por defecto, posiciones por defecto, copias que se añaden al final de su parte)."""
    names = [n for n in ORDER_ROW_DEFECTS if n in selected]
    ids, positions, extras = {}, {}, []
    if not names:
        return ids, positions, extras
    picker = Picker(rng, len(rows))
    for name in names:
        idx = picker.take(k)
        positions[name] = idx
        ids[name] = [rows[i]["order_id"] for i in idx]
        if name == "dup_exact":
            # TODO 7a: para cada posición de idx, añade a `extras` una COPIA exacta de la fila (dict(rows[i])).
            raise NotImplementedError
        elif name == "dup_near":
            # TODO 7b: igual, pero la copia tiene el MISMO order_id y su order_ts movido entre 1 y 5 minutos adelante.
            raise NotImplementedError
        else:
            INJECTORS[name](rows, idx, rng, ctx)
    return ids, positions, extras


def inject_customers(rows, rng, selected, k):
    ids, extras = {}, []
    names = [n for n in ("cust_dup_id", "cust_null_email") if n in selected]
    if not names:
        return ids, extras
    picker = Picker(rng, len(rows))
    if "cust_dup_id" in selected:
        idx = picker.take(k)
        extras = [dict(rows[i]) for i in idx]
        ids["cust_dup_id"] = [rows[i]["customer_id"] for i in idx]
    if "cust_null_email" in selected:
        idx = picker.take(k)
        for i in idx:
            rows[i]["email"] = None
        ids["cust_null_email"] = [rows[i]["customer_id"] for i in idx]
    return ids, extras


def inject_products(rows, rng, selected, k):
    ids = {}
    names = [n for n in ("prod_category_dirty", "prod_bad_price") if n in selected]
    if not names:
        return ids
    picker = Picker(rng, len(rows))
    if "prod_category_dirty" in selected:
        idx = picker.take(k)
        for n, i in enumerate(idx):
            c = rows[i]["category"]
            rows[i]["category"] = [c.upper(), f" {c}", f"{c.capitalize()} "][n % 3]
        ids["prod_category_dirty"] = [rows[i]["product_id"] for i in idx]
    if "prod_bad_price" in selected:
        idx = picker.take(k)
        for n, i in enumerate(idx):
            rows[i]["price_cents"] = 0 if n % 2 == 0 else -rng.randint(100, 5000)
        ids["prod_bad_price"] = [rows[i]["product_id"] for i in idx]
    return ids


# ----------------------------------------------------------------------------- escritura
def write_orders(out: Path, rows, extras, n_parts, drift, seed, h):
    rng_drift = rng_for(seed, "channel")
    files = []
    for p in range(n_parts):
        part = [r for r in rows if r["_part"] == p] + [r for r in extras if r["_part"] == p]
        is_drift = drift and p == n_parts - 1
        header = DRIFT_COLS if is_drift else ORDER_COLS
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(header)
        for r in part:
            if is_drift:
                w.writerow([r["order_id"], r["customer_id"], r["product_id"], r["order_ts"],
                            rng_drift.choice(CHANNELS), r["quantity"], r["unit_price"], r["amount"], r["status"]])
            else:
                w.writerow([r[c] for c in ORDER_COLS])
        data = buf.getvalue().encode("utf-8")
        name = f"orders_part_{p + 1:02d}.csv"
        (out / "orders" / name).write_bytes(data)       # bytes: mismo archivo en macOS y en Windows
        h.update(data)
        files.append({"file": f"orders/{name}", "rows": len(part), "header": header})
    return files


def write_customers(out: Path, rows, h):
    pages = max(1, -(-len(rows) // PAGE_SIZE))
    files = []
    for p in range(pages):
        chunk = rows[p * PAGE_SIZE:(p + 1) * PAGE_SIZE]
        doc = {"page": p + 1, "pages": pages, "page_size": PAGE_SIZE, "total": len(rows), "data": chunk}
        data = json.dumps(doc, ensure_ascii=False).encode("utf-8")
        name = f"customers_page_{p + 1:03d}.json"
        (out / "customers" / name).write_bytes(data)
        h.update(data)
        files.append({"file": f"customers/{name}", "rows": len(chunk)})
    return files


def write_products(out: Path, rows, h):
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError:
        raise SystemExit("Falta pyarrow en este entorno. Desde tu carpeta de misión: uv add pyarrow")
    schema = pa.schema([("product_id", pa.string()), ("name", pa.string()), ("category", pa.string()),
                        ("list_price", pa.decimal128(10, 2))])
    data = [{"product_id": r["product_id"], "name": r["name"], "category": r["category"],
             "list_price": Decimal(money(r["price_cents"]))} for r in rows]
    pq.write_table(pa.Table.from_pylist(data, schema=schema), out / "products" / "products.parquet", compression="zstd")
    h.update(json.dumps(data, default=str, sort_keys=True).encode("utf-8"))   # huella del contenido, no de los bytes del Parquet
    return [{"file": "products/products.parquet", "rows": len(rows)}]


# ----------------------------------------------------------------------------- orquestación
def parse_defects(arg: str) -> set[str]:
    if arg == "all":
        return set(DEFECTS)
    if arg == "none":
        return set()
    names = {x.strip() for x in arg.split(",") if x.strip()}
    unknown = names - set(DEFECTS)
    if unknown:
        raise SystemExit(f"Defectos desconocidos: {sorted(unknown)}. Válidos: {sorted(DEFECTS)}")
    return names


def generate(out, seed=42, orders=20000, customers=2000, products=150,
             start="2024-01-01", days=31, defects="all", rate=0.005) -> dict:
    out = Path(out)
    start_d = date.fromisoformat(start)
    selected = parse_defects(defects)
    n_parts = -(-days // DAYS_PER_PART)              # división hacia arriba
    for sub in ("orders", "customers", "products"):
        shutil.rmtree(out / sub, ignore_errors=True)  # solo borra SUS tres carpetas
        (out / sub).mkdir(parents=True, exist_ok=True)
    h = hashlib.sha256()

    # 1) datos limpios (cada tabla con su propio generador aleatorio)
    rng_p, rng_c, rng_o = rng_for(seed, "products"), rng_for(seed, "customers"), rng_for(seed, "orders")
    prod_rows = make_products(rng_p, products)
    cust_rows = make_customers(rng_c, customers, start_d)
    rows, cents = make_orders(rng_o, orders, start_d, days, customers, prod_rows)

    # 2) defectos: cuántas filas por defecto = round(rate × filas), mínimo 1
    k_o = max(1, round(rate * orders))
    k_c = max(1, round(rate * customers))
    k_p = max(1, round(rate * products))
    ctx = {"start": start_d, "days": days, "cents": cents}
    ids_o, pos_o, extras_o = inject_orders(rows, rng_o, selected, k_o, ctx)
    ids_c, extras_c = inject_customers(cust_rows, rng_c, selected, k_c)
    ids_p = inject_products(prod_rows, rng_p, selected, k_p)

    # 3) escribir archivos
    drift = "schema_drift" in selected
    order_files = write_orders(out, rows, extras_o, n_parts, drift, seed, h)
    cust_files = write_customers(out, cust_rows + extras_c, h)
    prod_files = write_products(out, prod_rows, h)

    # 4) la respuesta correcta
    all_ids = {**ids_o, **ids_c, **ids_p}
    if drift:
        all_ids["schema_drift"] = [order_files[-1]["file"]]
    defects_info = {n: {"table": DEFECTS[n][0], "kind": DEFECTS[n][1], "count": len(all_ids[n]), "ids": all_ids[n]}
                    for n in DEFECTS if n in all_ids}

    raw_rows = len(rows) + len(extras_o)
    # TODO 8: calcula lo que tu validador DEBERÍA encontrar (la respuesta del examen), con lo que ya tienes:
    #   by_reason        {defecto: cuántas filas}  solo para los defectos 'bad' de pedidos (ids_o) y los dos duplicados
    #   quarantine_rows  la suma de by_reason
    #   curated_cents    centavos de TODOS los pedidos buenos: los de `cents` cuya posición NO esté en un defecto 'bad'
    #                    (usa pos_o; las copias duplicadas no suman, y los defectos 'fixable' SÍ se quedan)
    #   fixed            {defecto: cuántas filas} para 'date_format_mixed' y 'status_dirty'
    by_reason, quarantine_rows, curated_cents, fixed = {}, 0, 0, {}
    raise NotImplementedError

    manifest = {
        "factory_version": FACTORY_VERSION,
        "seed": seed,
        "params": {"orders": orders, "customers": customers, "products": products, "start": start,
                   "days": days, "defects": sorted(selected), "rate": rate},
        "files": {"orders": order_files, "customers": cust_files, "products": prod_files},
        "defects": defects_info,
        "schema_drift": ({"file": order_files[-1]["file"], "renamed": {"total_amount": "amount"},
                          "extra_columns": ["channel"]} if drift else None),
        "expected": {
            "orders": {"raw_rows": raw_rows, "curated_rows": raw_rows - quarantine_rows,
                       "quarantine_rows": quarantine_rows, "quarantine_by_reason": by_reason, "fixed": fixed,
                       "curated_amount_sum": money(curated_cents)},
            "customers": {"raw_rows": len(cust_rows) + len(extras_c), "dup_rows": len(ids_c.get("cust_dup_id", [])),
                          "null_email": len(ids_c.get("cust_null_email", []))},
            "products": {"raw_rows": len(prod_rows), "category_dirty": len(ids_p.get("prod_category_dirty", [])),
                         "bad_price": len(ids_p.get("prod_bad_price", []))},
        },
        "fingerprint": h.hexdigest(),
    }
    (out / "MANIFEST.json").write_bytes(json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=False).encode("utf-8"))
    return manifest


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="delab_factory", description="Data Factory v1 de DE Lab")
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate", help="genera clientes, productos y pedidos con defectos controlados")
    g.add_argument("--out", required=True, help="carpeta de salida (por ejemplo data/raw)")
    g.add_argument("--seed", type=int, default=42)
    g.add_argument("--orders", type=int, default=20000)
    g.add_argument("--customers", type=int, default=2000)
    g.add_argument("--products", type=int, default=150)
    g.add_argument("--start", default="2024-01-01", help="primer día (AAAA-MM-DD)")
    g.add_argument("--days", type=int, default=31)
    g.add_argument("--defects", default="all", help="all, none o una lista separada por comas")
    g.add_argument("--rate", type=float, default=0.005, help="fracción de filas por defecto (0.005 = 0,5 %%)")
    args = ap.parse_args(argv)

    m = generate(args.out, args.seed, args.orders, args.customers, args.products,
                 args.start, args.days, args.defects, args.rate)
    e = m["expected"]["orders"]
    print(f"Data Factory v{m['factory_version']} · semilla {m['seed']} · {len(m['defects'])} tipos de defecto")
    print(f"  pedidos: {e['raw_rows']} filas en {len(m['files']['orders'])} archivos")
    print(f"  clientes: {m['expected']['customers']['raw_rows']} · productos: {m['expected']['products']['raw_rows']}")
    print(f"  fingerprint: {m['fingerprint'][:16]}")
    print(f"  MANIFEST.json escrito en {Path(args.out) / 'MANIFEST.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
