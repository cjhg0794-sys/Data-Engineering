"""SOLO PARA EL EVALUADOR · aplica una mutación sutil a una carpeta de pedidos hecha con delab_factory.py.

Receta (en tu computador, con el delab_factory.py de referencia o el del estudiante):
    uv run python delab_factory.py generate --out chaos_base --seed 42 --start 2024-02-01 --days 29 --orders 6000 --defects none
    uv run python chaos_mutate.py --src chaos_base/orders --dst chaos_out/orders --mutation cents

Usa --seed 42 (la semilla por defecto): el catálogo de productos sale idéntico al del estudiante
(cada tabla tiene su propio generador aleatorio), así que los precios cuadran con SU products.parquet.

Entrega SOLO la carpeta chaos_out/orders (comprimida en un .zip) y NO le digas qué cambiaste.
El estudiante debe correr su validador sobre febrero (ventana 2024-02-01 a 2024-03-01) usando sus
propios clientes y productos (mismos rangos de ids), y detectar y explicar qué pasó.

Mutaciones:
    cents         el archivo 3 trae unit_price y amount en CENTAVOS (x100) y sigue siendo coherente:
                  ninguna regla de fila protesta. Solo un perfil por archivo o una regla contra el
                  catálogo de productos lo delata.
    copy_file     orders_part_02.csv se envía dos veces (copia exacta con otro nombre):
                  todas sus filas son duplicados exactos y el freno debe activarse.
    swap_columns  en el archivo 4 los VALORES de quantity y unit_price están intercambiados, pero el
                  encabezado sigue igual: el esquema "cuadra" y los valores no.
"""
from __future__ import annotations

import argparse
import csv
import shutil
import sys
from decimal import Decimal
from pathlib import Path


def read_rows(path: Path) -> list[list[str]]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.reader(f))


def write_rows(path: Path, rows: list[list[str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def to_cents(value: str) -> str:
    return str((Decimal(value) * 100).quantize(Decimal("1")))


def mut_cents(dst: Path) -> str:
    path = sorted(dst.glob("orders_part_*.csv"))[2]
    rows = read_rows(path)
    h = rows[0]
    iu, ia = h.index("unit_price"), h.index("amount")
    for r in rows[1:]:
        r[iu], r[ia] = to_cents(r[iu]), to_cents(r[ia])
    write_rows(path, rows)
    return f"{path.name}: unit_price y amount multiplicados por 100 ({len(rows) - 1} filas)"


def mut_copy_file(dst: Path) -> str:
    src = sorted(dst.glob("orders_part_*.csv"))[1]
    copy = dst / src.name.replace(".csv", "_reenvio.csv")
    shutil.copyfile(src, copy)
    return f"{copy.name}: copia exacta de {src.name}"


def mut_swap_columns(dst: Path) -> str:
    path = sorted(dst.glob("orders_part_*.csv"))[3]
    rows = read_rows(path)
    h = rows[0]
    iq, iu = h.index("quantity"), h.index("unit_price")
    for r in rows[1:]:
        r[iq], r[iu] = r[iu], r[iq]
    write_rows(path, rows)
    return f"{path.name}: quantity y unit_price intercambiados ({len(rows) - 1} filas)"


MUTATIONS = {"cents": mut_cents, "copy_file": mut_copy_file, "swap_columns": mut_swap_columns}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Mutaciones sutiles para el caos de la Misión 04")
    ap.add_argument("--src", required=True, help="carpeta orders/ de partida")
    ap.add_argument("--dst", required=True, help="carpeta orders/ de salida (se crea)")
    ap.add_argument("--mutation", required=True, choices=sorted(MUTATIONS))
    args = ap.parse_args(argv)
    src, dst = Path(args.src), Path(args.dst)
    if not list(src.glob("orders_part_*.csv")):
        print(f"No hay orders_part_*.csv en {src}", file=sys.stderr)
        return 2
    shutil.copytree(src, dst, dirs_exist_ok=True)
    print("Aplicado ->", MUTATIONS[args.mutation](dst))
    return 0


if __name__ == "__main__":
    sys.exit(main())
