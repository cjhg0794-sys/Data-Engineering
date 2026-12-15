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
    # TODO B1 · el calendario: una ejecución por mes, el día 1 a las 00:00 UTC, CON data interval.
    #           Usa CronDataIntervalTimetable (ya está importado) con una expresión cron de 5 campos.
    schedule=___,
    start_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
    end_date=datetime(2024, 3, 31, tzinfo=timezone.utc),                  # los datos del curso llegan hasta marzo de 2024
    # TODO B2 · no lances de golpe todos los meses perdidos y que corra UNA ejecución a la vez.
    catchup=___,
    max_active_runs=___,
    params={"month": Param("", type="string", description="AAAA-MM. Vacío = el mes del data interval.")},
    # TODO B3 · para TODAS las tareas: 2 reintentos, 20 segundos entre ellos y alerta_fallo cuando fallen del todo.
    default_args=___,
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

    # TODO B4 · un tope de 20 minutos para esta tarea y avisa a Airflow de que produce el dato RAW_TLC.
    @task(___)
    def ingerir(**contexto) -> dict:
        """Llama a ingest.py para el mes. Es seguro repetirla: ingest.py omite lo que no cambió."""
        mes = mes_a_ingerir(contexto)
        print(f"Ingiriendo el mes {mes}")
        fallo_de_prueba()
        return ejecutar_ingesta(mes)

    # TODO B5 · primero esperar la fuente y DESPUÉS ingerir (una línea).
    ___


taxi_city_mensual()
