"""Taxi City · ingesta mensual (Misión 03).

Una ejecución por mes. Cada ejecución ingiere el mes con que EMPIEZA su data interval:
la ejecución que corre el 1 de febrero (intervalo 1-ene → 1-feb) ingiere enero.
También se puede disparar a mano con el parámetro `month` (AAAA-MM).
El trabajo pesado lo hace TU ingest.py de la Misión 01; Airflow solo decide cuándo, en qué orden y qué hacer si falla.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from airflow.sdk import Param, dag, task
from airflow.timetables.interval import CronDataIntervalTimetable

from taxi_common import (
    RAW_TLC,
    alerta_fallo,
    ejecutar_ingesta,
    fallo_de_prueba,
    fuente_disponible,
    mes_a_ingerir,
)


@dag(
    dag_id="taxi_city_mensual",
    schedule=CronDataIntervalTimetable("0 0 1 * *", timezone="UTC"),      # el día 1 de cada mes a las 00:00, con data interval
    start_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
    end_date=datetime(2024, 3, 31, tzinfo=timezone.utc),                  # los datos del curso llegan hasta marzo de 2024
    catchup=False,                                                        # no lances de golpe todos los meses perdidos
    max_active_runs=1,                                                    # una ejecución a la vez: nada de carreras
    params={"month": Param("", type="string", description="AAAA-MM. Vacío = el mes del data interval.")},
    default_args={
        "retries": 2,
        "retry_delay": timedelta(seconds=20),
        "on_failure_callback": alerta_fallo,
    },
    tags=["delab", "p03"],
    doc_md=__doc__,
)
def taxi_city_mensual():
    @task.sensor(poke_interval=30, timeout=120, mode="reschedule")
    def esperar_fuente(**contexto) -> bool:
        """Espera a que la TLC haya publicado el archivo del mes (reschedule: no ocupa un worker mientras espera)."""
        mes = mes_a_ingerir(contexto)
        existe = fuente_disponible(mes)
        print(f"¿Existe el archivo de {mes} en la TLC? {existe}")
        return existe

    @task(execution_timeout=timedelta(minutes=20), outlets=[RAW_TLC])
    def ingerir(**contexto) -> dict:
        """Llama a ingest.py para el mes. Es seguro repetirla: ingest.py omite lo que no cambió."""
        mes = mes_a_ingerir(contexto)
        print(f"Ingiriendo el mes {mes}")
        fallo_de_prueba()
        return ejecutar_ingesta(mes)

    esperar_fuente() >> ingerir()


taxi_city_mensual()
