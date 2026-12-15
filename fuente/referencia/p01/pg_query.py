"""Ejecuta un archivo .sql contra tu PostgreSQL y mide cuánto tarda cada sentencia.

Antes:  set -a; source .env; set +a                 # PGHOST, PGUSER, PGPASSWORD, PGDATABASE, PGSSLMODE
Uso:    uv run python pg_query.py sql/pg_queries.sql

Las sentencias se separan por ';' (no pongas ';' dentro de textos ni de comentarios).
"""
import sys
import time
from pathlib import Path

import psycopg

MAX_FILAS = 40   # cuántas filas de cada resultado se imprimen


def sentencias(texto: str) -> list[str]:
    """Parte el archivo en sentencias y descarta los trozos que solo tienen comentarios."""
    salida = []
    for bloque in texto.split(";"):
        codigo = [l for l in bloque.splitlines() if l.strip() and not l.strip().startswith("--")]
        if codigo:
            salida.append(bloque.strip())
    return salida


def main(ruta: str) -> int:
    lista = sentencias(Path(ruta).read_text(encoding="utf-8"))
    # autocommit=True: cada sentencia se confirma sola (así CREATE TABLE o CREATE INDEX quedan guardados).
    with psycopg.connect(autocommit=True) as conn, conn.cursor() as cur:
        for i, sql in enumerate(lista, start=1):
            t0 = time.perf_counter()
            cur.execute(sql)
            filas = cur.fetchall() if cur.description else []
            segundos = time.perf_counter() - t0
            titulo = next((l.strip() for l in sql.splitlines() if l.strip() and not l.strip().startswith("--")), sql[:60])
            print(f"\n[{i}/{len(lista)}] {titulo[:70]}\n    {segundos:.3f} s · {len(filas)} filas")
            for fila in filas[:MAX_FILAS]:
                print("   ", *fila)
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("uso: uv run python pg_query.py sql/archivo.sql")
    sys.exit(main(sys.argv[1]))
