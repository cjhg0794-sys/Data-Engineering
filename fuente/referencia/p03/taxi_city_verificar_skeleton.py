"""Taxi City · verificación (Misión 03). Se dispara SOLA cuando la ingesta mensual actualiza el Asset RAW_TLC."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from airflow.sdk import dag, task

from taxi_common import P03, RAW_TLC, alerta_fallo, correr_en_p01


@dag(
    dag_id="taxi_city_verificar",
    # TODO C1 · por dato, no por reloj: este DAG corre cuando se actualiza el Asset RAW_TLC (una lista con ese asset).
    schedule=___,
    start_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
    catchup=False,
    default_args={"retries": 1, "retry_delay": timedelta(seconds=20), "on_failure_callback": alerta_fallo},
    tags=["delab", "p03"],
    doc_md=__doc__,
)
def taxi_city_verificar():
    @task
    def verificar() -> str:
        """Lista lo que hay bajo raw/tlc_trips/ y compara los tamaños con los de la Misión 01."""
        salida = correr_en_p01(["uv", "run", "python", str(P03 / "verificar_raw.py"), "--prefijo", "raw/tlc_trips/"])
        return salida.strip().splitlines()[-1]                           # la última línea es el JSON con el resumen

    verificar()


taxi_city_verificar()
