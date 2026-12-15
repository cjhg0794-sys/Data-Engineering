"""Piezas compartidas por los DAGs de Taxi City (Misión 03).

Vive en dags/ para que Airflow la encuentre al importar. Casi todo es Python normal que podrías
probar sin Airflow; lo único de Airflow aquí es el Asset (el "dato" que produce la ingesta).
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from airflow.sdk import Asset

P03 = Path(__file__).resolve().parent.parent                              # ~/de-lab/misiones/p03
P01 = Path(os.environ.get("DELAB_P01_DIR", str(P03.parent / "p01")))      # ~/de-lab/misiones/p01 (tu ingest.py de la Misión 01)
ALERTAS = P03 / "airflow_home" / "alertas"                                # aquí se anotan las alertas
MES_OK = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")                           # AAAA-MM
TLC_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_{ym}.parquet"


def leer_env(ruta: Path = P03 / ".env") -> dict[str, str]:
    """Lee un archivo .env (una línea NOMBRE=valor por variable) y lo devuelve como diccionario."""
    datos: dict[str, str] = {}
    if ruta.exists():
        for linea in ruta.read_text(encoding="utf-8").splitlines():
            linea = linea.strip()
            if not linea or linea.startswith("#") or "=" not in linea:
                continue
            nombre, _, valor = linea.partition("=")
            datos[nombre.strip()] = valor.strip().strip("'\"")
    return datos


# Un Asset es un nombre + una dirección que identifica un dato. Productor y consumidor deben usar el MISMO.
RAW_TLC = Asset(name="taxi_city_raw_tlc", uri=f"s3://{leer_env().get('DELAB_BUCKET', 'sin-bucket')}/raw/tlc_trips/")


def mes_a_ingerir(contexto) -> str:
    """Qué mes toca: el parámetro `month` si lo escribiste a mano; si no, el mes con que EMPIEZA el data interval."""
    manual = str((contexto.get("params") or {}).get("month") or "").strip()
    if manual:
        mes = manual
    else:
        inicio = contexto.get("data_interval_start")
        if inicio is None:
            raise ValueError("Esta ejecución no trae data interval: escribe el parámetro month (AAAA-MM).")
        mes = inicio.strftime("%Y-%m")
    if not MES_OK.match(mes):
        raise ValueError(f"Mes inválido: {mes!r}. Usa el formato AAAA-MM, por ejemplo 2024-02.")
    return mes


def comando_ingesta(mes: str) -> list[str]:
    """El comando que ejecutarías tú a mano: `uv run python ingest.py --months AAAA-MM`, pero sobre el proyecto de la Misión 01."""
    return ["uv", "run", "--project", str(P01), "python", str(P01 / "ingest.py"), "--months", mes]


def correr_en_p01(comando: list[str], timeout: int = 900) -> str:
    """Ejecuta un comando con el entorno de la Misión 01 (boto3, requests) y las variables del .env de ESTA misión."""
    entorno = {**os.environ, **leer_env()}
    entorno.pop("VIRTUAL_ENV", None)          # que uv use el entorno de la Misión 01, no el de Airflow
    r = subprocess.run(comando, cwd=P01, env=entorno, capture_output=True, text=True, timeout=timeout)
    print(r.stdout)
    if r.returncode != 0:
        print(r.stderr)
        raise RuntimeError(f"El comando terminó con código {r.returncode}: {' '.join(comando[:6])} …")
    return r.stdout


def ejecutar_ingesta(mes: str) -> dict:
    """Llama a TU ingest.py para un mes. Los contadores dependen de los mensajes de tu script (son informativos)."""
    if not MES_OK.match(mes):
        raise ValueError(f"Mes inválido: {mes!r}. Usa el formato AAAA-MM.")
    salida = correr_en_p01(comando_ingesta(mes))
    return {"mes": mes, "subidos": salida.count("bytes ->"), "omitidos": salida.count("ya estaba")}


def fuente_disponible(mes: str) -> bool:
    """¿Ya publicó la TLC el archivo de ese mes? HEAD no descarga nada. 403/404 = todavía no existe."""
    pedido = urllib.request.Request(TLC_URL.format(ym=mes), method="HEAD", headers={"User-Agent": "delab-learning/1.0"})
    try:
        with urllib.request.urlopen(pedido, timeout=20) as r:
            return r.status == 200
    except urllib.error.HTTPError as e:
        if e.code in (403, 404):
            return False
        raise


def fallo_de_prueba() -> None:
    """Si existe el archivo .fallar_una_vez, lo borra y falla. El reintento ya no lo encuentra y pasa."""
    marca = P03 / ".fallar_una_vez"
    if marca.exists():
        marca.unlink()
        raise RuntimeError("Fallo de prueba a propósito (borré .fallar_una_vez): el reintento debería funcionar.")


def alerta_fallo(contexto) -> None:
    """Callback de fallo: deja una línea JSON en airflow_home/alertas/alertas.log y, si hay, avisa a un webhook."""
    ti = contexto.get("task_instance") or contexto.get("ti")
    registro = {
        "cuando": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dag": getattr(ti, "dag_id", None),
        "tarea": getattr(ti, "task_id", None),
        "run_id": getattr(ti, "run_id", None) or contexto.get("run_id"),
        "error": str(contexto.get("exception", ""))[:500],
    }
    ALERTAS.mkdir(parents=True, exist_ok=True)
    with open(ALERTAS / "alertas.log", "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")
    url = leer_env().get("ALERTA_WEBHOOK_URL") or os.environ.get("ALERTA_WEBHOOK_URL")
    if url:                                    # opcional: un webhook de Slack, Discord o Teams; no hace falta para la misión
        try:
            cuerpo = json.dumps({"text": f"Airflow falló: {registro['dag']} / {registro['tarea']} · {registro['error']}"}).encode()
            pedido = urllib.request.Request(url, data=cuerpo, headers={"Content-Type": "application/json"}, method="POST")
            urllib.request.urlopen(pedido, timeout=10).close()
        except Exception as e:                 # una alerta que falla nunca debe romper nada más
            print(f"No pude avisar al webhook: {e}")
