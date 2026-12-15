"""Validación de pedidos: capa raw -> curated + quarantine, con reporte y código de salida (ESQUELETO).

Uso:
    uv run python validate.py --raw data/raw --out data/out --start 2024-01-01 --end 2024-02-01
    uv run python validate.py --raw data/raw --out data/out --start 2024-01-01 --end 2024-02-01 --on-bad fail
    uv run python validate.py --raw data/raw --out data/out --start 2024-01-01 --end 2024-02-01 --max-bad-pct 3

Códigos de salida:
    0  todo bien (o el rechazo quedó dentro del umbral --max-bad-pct)
    1  se violaron reglas: modo fail con filas malas, o el freno de seguridad se activó
    2  error de uso o de esquema: faltan columnas, no hay archivos, fechas mal escritas

Tu trabajo: completa los 7 TODO. Todo lo demás ya viene hecho.
"""
from __future__ import annotations

import argparse
import csv
import json
import shutil
import sys
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

ORDER_COLS = ["order_id", "customer_id", "product_id", "order_ts", "quantity", "unit_price", "amount", "status"]
ALIASES = {"total_amount": "amount"}            # el proveedor confirmó: total_amount es el mismo importe
STATUSES = ["paid", "shipped", "cancelled", "refunded"]
TS_ISO = "%Y-%m-%dT%H:%M:%S"
TS_VENDOR = "%d/%m/%Y %H:%M"                    # día/mes/año: así lo documenta el proveedor
CENT = Decimal("0.01")

SCHEMA = pa.schema([
    ("order_id", pa.string()), ("customer_id", pa.string()), ("product_id", pa.string()),
    ("order_ts", pa.timestamp("us")), ("quantity", pa.int32()),
    ("unit_price", pa.decimal128(10, 2)), ("amount", pa.decimal128(12, 2)),
    ("status", pa.string()), ("dq_reason", pa.string()),
])


class RowError(Exception):
    """Una fila rompe una regla. `reason` es el nombre corto que se guarda en la cuarentena."""

    def __init__(self, reason: str, detail: str = ""):
        super().__init__(f"{reason}: {detail}" if detail else reason)
        self.reason = reason


class SchemaError(Exception):
    """El archivo no se puede leer con seguridad (faltan columnas, no hay archivos...)."""


# ----------------------------------------------------------------------------- lectores de valores
def parse_ts(text: str):
    """Devuelve (datetime, formato) o (None, None) si no se puede leer en ninguno de los dos formatos."""
    text = text.strip()
    for fmt in (TS_ISO, TS_VENDOR):
        try:
            return datetime.strptime(text, fmt), fmt
        except ValueError:
            continue
    return None, None


def parse_money(text: str):
    """Decimal finito o None. Nunca float: el dinero se calcula con Decimal."""
    try:
        d = Decimal(text.strip())
    except InvalidOperation:
        return None
    return d if d.is_finite() else None


# ----------------------------------------------------------------------------- reglas (una por función)
# `row` es un dict de TEXTO con las 8 columnas de ORDER_COLS. Cada regla lanza RowError("motivo", detalle) si falla.
# Los motivos tienen nombres FIJOS: son los mismos del manifiesto de tu Data Factory.
def check_keys(row):
    """TODO 1: customer_id y product_id no pueden estar vacíos (ni ser solo espacios).
    Motivos: 'null_customer_id' y 'null_product_id'."""
    raise NotImplementedError


def check_date(row, start, end, fixes):
    """TODO 2: lee order_ts con parse_ts. Si no se puede leer: 'date_impossible'. Si cae fuera de [start, end):
    'date_out_of_range'. Si venía en formato del proveedor (TS_VENDOR) es ARREGLABLE: añade 'date_format_mixed'
    a la lista `fixes` y sigue. Devuelve el datetime."""
    raise NotImplementedError


def check_amount(row):
    """TODO 3: en este orden: amount no es un número -> 'amount_text'; amount < 0 -> 'amount_negative';
    quantity no es entero -> 'quantity_invalid'; unit_price no es número -> 'unit_price_invalid';
    cantidad × precio ≠ importe -> 'amount_mismatch'. Devuelve (cantidad, precio unitario, importe)."""
    raise NotImplementedError


def check_status(row, fixes):
    """TODO 4: el estado se normaliza con strip() y lower(). Si cambió al normalizar es ARREGLABLE: añade
    'status_dirty' a `fixes`. Si, normalizado, no está en STATUSES: 'status_unknown'. Devuelve el estado normalizado."""
    raise NotImplementedError


def check_refs(row, ctx):
    """TODO 5: llaves foráneas. ctx['customers'] y ctx['products'] son conjuntos de ids que SÍ existen.
    Cliente inexistente: 'orphan_customer'. Producto inexistente: 'orphan_product'."""
    raise NotImplementedError


def check_duplicate(row, seen):
    """TODO 6: `seen` es un dict {order_id: tupla con los 8 valores originales de la primera fila vista}.
    Si el order_id ya estaba: 'dup_exact' si la fila es IDÉNTICA a la primera, 'dup_near' si cambia algo.
    Si no estaba, anótalo en `seen`."""
    raise NotImplementedError


def validate_row(row, ctx):
    """Aplica todas las reglas en orden. Devuelve (fila tipada, arreglos). Lanza RowError si no se puede salvar."""
    fixes: list[str] = []
    check_keys(row)
    ts = check_date(row, ctx["start"], ctx["end"], fixes)
    qty, unit, amount = check_amount(row)
    status = check_status(row, fixes)
    check_refs(row, ctx)
    check_duplicate(row, ctx["seen"])
    typed = {"order_id": row["order_id"].strip(), "customer_id": row["customer_id"].strip(),
             "product_id": row["product_id"].strip(), "order_ts": ts, "quantity": qty,
             "unit_price": unit.quantize(CENT), "amount": amount.quantize(CENT), "status": status, "dq_reason": None}
    return typed, fixes


def loose_typed(row, reason):
    """Para el modo flag: lo mejor que se pueda tipar de una fila mala (None donde no se puede)."""
    ts, _ = parse_ts(row["order_ts"])
    unit, amount = parse_money(row["unit_price"]), parse_money(row["amount"])
    try:
        qty = int(row["quantity"])
    except ValueError:
        qty = None
    return {"order_id": row["order_id"].strip(), "customer_id": row["customer_id"].strip() or None,
            "product_id": row["product_id"].strip() or None, "order_ts": ts, "quantity": qty,
            "unit_price": unit.quantize(CENT) if unit is not None else None,
            "amount": amount.quantize(CENT) if amount is not None else None,
            "status": row["status"].strip().lower() or None, "dq_reason": reason}


# ----------------------------------------------------------------------------- lectura de archivos
def check_dims(raw: Path):
    """Clientes (JSON) y productos (Parquet): carga los ids para las llaves foráneas y cuenta sus defectos."""
    pages = sorted((raw / "customers").glob("customers_page_*.json"))
    prod_file = raw / "products" / "products.parquet"
    if not pages or not prod_file.exists():
        raise SchemaError(f"faltan clientes o productos dentro de {raw}")
    seen, dup, null_email, rows = set(), 0, 0, 0
    for p in pages:
        for c in json.loads(p.read_text(encoding="utf-8"))["data"]:
            rows += 1
            if c["customer_id"] in seen:
                dup += 1
            seen.add(c["customer_id"])
            if not c.get("email"):
                null_email += 1
    prods = pq.read_table(prod_file).to_pylist()
    product_ids = {r["product_id"] for r in prods}
    report = {
        "customers": {"raw_rows": rows, "dup_rows": dup, "null_email": null_email},
        "products": {"raw_rows": len(prods),
                     "category_dirty": sum(1 for r in prods if r["category"] != r["category"].strip().lower()),
                     "bad_price": sum(1 for r in prods if r["list_price"] is None or r["list_price"] <= 0)},
    }
    return seen, product_ids, report


def process(raw: Path, ctx, drift_log):
    """Lee cada parte de pedidos y valida fila por fila. Devuelve una lista de resultados."""
    files = sorted((raw / "orders").glob("orders_part_*.csv"))
    if not files:
        raise SchemaError(f"no hay archivos orders_part_*.csv dentro de {raw / 'orders'}")
    results = []
    for path in files:
        with path.open(encoding="utf-8", newline="") as f:
            header = next(csv.reader([f.readline()]))
            names = [ALIASES.get(h.strip(), h.strip()) for h in header]
            missing = [c for c in ORDER_COLS if c not in names]
            if missing:
                raise SchemaError(f"{path.name}: faltan columnas {missing}")
            extra = [h for h, n in zip(header, names) if n not in ORDER_COLS]
            renamed = {h: n for h, n in zip(header, names) if h != n}
            if extra or renamed or [n for n in names if n in ORDER_COLS] != ORDER_COLS:
                drift_log.append({"file": path.name, "renamed": renamed, "extra": extra, "header": header})
            pos = {n: i for i, n in enumerate(names)}
            for line_no, line in enumerate(f, start=2):
                line = line.rstrip("\r\n")
                if not line:
                    continue
                fields = next(csv.reader([line]))
                row = {c: (fields[pos[c]] if pos[c] < len(fields) else "") for c in ORDER_COLS}
                base = {"file": path.name, "line_no": line_no, "raw_line": line}
                try:
                    typed, fixes = validate_row(row, ctx)
                    results.append({**base, "reason": None, "fixes": fixes, "typed": typed})
                except RowError as e:
                    results.append({**base, "reason": e.reason, "fixes": [], "typed": loose_typed(row, e.reason)})
    return results


# ----------------------------------------------------------------------------- escritura
def write_curated(rows, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pylist(rows, schema=SCHEMA), path, compression="zstd")


def write_quarantine(bad, path: Path, run_id: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for r in bad:
            f.write(json.dumps({"run_id": run_id, "reason": r["reason"], "source_file": r["file"],
                                "line_no": r["line_no"], "raw_line": r["raw_line"]}, ensure_ascii=False) + "\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Valida pedidos: raw -> curated + quarantine")
    ap.add_argument("--raw", required=True, help="carpeta con orders/, customers/ y products/")
    ap.add_argument("--out", required=True, help="carpeta de salida (curated/, quarantine/, report.json)")
    ap.add_argument("--start", required=True, help="primer día de la ventana, AAAA-MM-DD (incluido)")
    ap.add_argument("--end", required=True, help="día siguiente al último, AAAA-MM-DD (excluido)")
    ap.add_argument("--on-bad", choices=["fail", "quarantine", "flag"], default="quarantine")
    ap.add_argument("--max-bad-pct", type=float, default=10.0, help="freno: si se aparta más de este %%, no se publica")
    args = ap.parse_args(argv)

    try:
        start = datetime.strptime(args.start, "%Y-%m-%d")
        end = datetime.strptime(args.end, "%Y-%m-%d")
    except ValueError as e:
        print(f"ERROR de uso: fecha mal escrita ({e})", file=sys.stderr)
        return 2

    run_id = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    raw, out = Path(args.raw), Path(args.out)
    drift_log: list[dict] = []
    try:
        customers, products, dims = check_dims(raw)
        ctx = {"start": start, "end": end, "customers": customers, "products": products, "seen": {}}
        results = process(raw, ctx, drift_log)
    except (SchemaError, FileNotFoundError) as e:
        print(f"ERROR de esquema o de archivos: {e}", file=sys.stderr)
        return 2

    ok = [r for r in results if r["reason"] is None]
    bad = [r for r in results if r["reason"] is not None]
    total = len(results)
    bad_pct = round(100 * len(bad) / total, 2) if total else 0.0
    curated = results if args.on_bad == "flag" else ok

    # TODO 7: decide qué se publica y con qué código de salida, según --on-bad.
    #   modo        situación                          curated                     quarantine   código
    #   fail        hay alguna fila mala               no                          no           1
    #   fail        no hay filas malas                 sí                          no           0
    #   quarantine  % de malas <= --max-bad-pct        sí (solo las buenas)        sí           0
    #   quarantine  % de malas >  --max-bad-pct (FRENO) no                         sí (para diagnosticar)  1
    #   flag        siempre                            sí (todas, con dq_reason)   no           0
    publish_curated, publish_quarantine, code = True, False, 0
    raise NotImplementedError

    for sub in ("curated", "quarantine"):
        shutil.rmtree(out / sub, ignore_errors=True)
    out.mkdir(parents=True, exist_ok=True)
    if publish_curated:
        write_curated([r["typed"] for r in curated], out / "curated" / "orders.parquet")
    if publish_quarantine:
        write_quarantine(bad, out / "quarantine" / "orders.jsonl", run_id)

    amounts = [r["typed"]["amount"] for r in curated if r["typed"]["amount"] is not None]
    report = {
        "run_id": run_id, "mode": args.on_bad, "max_bad_pct": args.max_bad_pct, "window": [args.start, args.end],
        "raw_rows": total,
        "curated_rows": len(curated) if publish_curated else 0,
        "quarantine_rows": len(bad) if args.on_bad == "quarantine" else 0,
        "flagged_rows": len(bad) if args.on_bad == "flag" else 0,
        "bad_pct": bad_pct, "published": publish_curated, "exit_code": code,
        "quarantine_by_reason": dict(Counter(r["reason"] for r in bad)),
        "fixed": dict(Counter(x for r in ok for x in r["fixes"])),
        "curated_amount_sum": str(sum(amounts, Decimal("0.00"))) if publish_curated else None,
        "schema_drift": drift_log, **dims,
    }
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False), encoding="utf-8")

    print(f"Validación ({args.on_bad}) · {total} filas leídas · {len(bad)} malas ({bad_pct} %)")
    for reason, n in sorted(report["quarantine_by_reason"].items(), key=lambda kv: -kv[1]):
        print(f"  {reason:<20} {n}")
    for d in drift_log:
        print(f"  AVISO esquema distinto en {d['file']}: renombradas {d['renamed']}, columnas extra {d['extra']}")
    if code:
        print(f"SALIDA {code}: no se publicó la capa curated (modo {args.on_bad}, rechazo {bad_pct} %).", file=sys.stderr)
    else:
        print(f"SALIDA 0 · curated: {report['curated_rows']} filas · cuarentena: {report['quarantine_rows']}")
    return code


if __name__ == "__main__":
    sys.exit(main())
