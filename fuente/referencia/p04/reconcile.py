"""Reconciliación: compara lo que encontró tu validador con la respuesta de tu manifiesto.

Uso:
    uv run python reconcile.py --manifest data/raw/MANIFEST.json --report data/out/report.json

Sale con 0 si todo coincide y con 1 si hay alguna diferencia (así un orquestador puede detenerse).
Solo tiene sentido con el modo quarantine: ahí la regla de oro es  raw = curated + cuarentena.
"""
from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal
from pathlib import Path


def load(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Compara report.json con MANIFEST.json")
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--report", required=True)
    args = ap.parse_args(argv)

    manifest, report = load(args.manifest), load(args.report)
    if report.get("mode") != "quarantine" or not report.get("published"):
        print("Este reporte no es de una corrida quarantine publicada: no hay nada que reconciliar.", file=sys.stderr)
        return 2

    exp = manifest["expected"]
    eo = exp["orders"]
    checks = [
        ("pedidos: filas raw", eo["raw_rows"], report["raw_rows"]),
        ("pedidos: filas curated", eo["curated_rows"], report["curated_rows"]),
        ("pedidos: filas en cuarentena", eo["quarantine_rows"], report["quarantine_rows"]),
        ("raw = curated + cuarentena", report["raw_rows"], report["curated_rows"] + report["quarantine_rows"]),
        ("importe total curated", Decimal(eo["curated_amount_sum"]), Decimal(report["curated_amount_sum"])),
    ]
    reasons = sorted(set(eo["quarantine_by_reason"]) | set(report["quarantine_by_reason"]))
    for r in reasons:
        checks.append((f"cuarentena · {r}", eo["quarantine_by_reason"].get(r, 0), report["quarantine_by_reason"].get(r, 0)))
    for r in sorted(set(eo["fixed"]) | set(report["fixed"])):
        checks.append((f"arreglados · {r}", eo["fixed"].get(r, 0), report["fixed"].get(r, 0)))
    for tabla in ("customers", "products"):
        for campo, esperado in exp[tabla].items():
            checks.append((f"{tabla} · {campo}", esperado, report[tabla].get(campo)))
    drift = manifest.get("schema_drift")
    esperados = [drift["file"].split("/")[-1]] if drift else []
    encontrados = sorted(d["file"] for d in report["schema_drift"])
    checks.append(("esquema distinto en archivos", esperados, encontrados))

    malos = 0
    for nombre, esperado, obtenido in checks:
        ok = esperado == obtenido
        malos += 0 if ok else 1
        marca = "OK " if ok else "DIF"
        extra = "" if ok else f"   <- esperado {esperado}, tu validador {obtenido}"
        print(f"[{marca}] {nombre:<34} {obtenido}{extra}")
    print(f"\n{len(checks) - malos} de {len(checks)} comprobaciones coinciden.")
    return 1 if malos else 0


if __name__ == "__main__":
    sys.exit(main())
