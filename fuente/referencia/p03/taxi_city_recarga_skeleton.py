"""Taxi City · recarga de varios meses (Misión 03). Solo se dispara a mano, con el parámetro `months`.

Dynamic task mapping: una tarea `ingerir_mes` POR CADA mes de la lista. Cuántas son se decide en tiempo de ejecución.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from airflow.sdk import Param, dag, task

from taxi_common import MES_OK, alerta_fallo, ejecutar_ingesta


@dag(
    dag_id="taxi_city_recarga",
    schedule=None,                                                       # sin calendario: solo a mano
    start_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
    catchup=False,
    params={"months": Param("2024-01,2024-02,2024-03", type="string", description="Meses AAAA-MM separados por comas.")},
    default_args={"retries": 2, "retry_delay": timedelta(seconds=20), "on_failure_callback": alerta_fallo},
    tags=["delab", "p03"],
    doc_md=__doc__,
)
def taxi_city_recarga():
    @task
    def listar_meses(**contexto) -> list[str]:
        """Convierte el texto 'AAAA-MM,AAAA-MM,…' en una lista validada y sin repetidos."""
        crudo = str(contexto["params"].get("months", ""))
        meses = sorted({m.strip() for m in crudo.split(",") if m.strip()})
        malos = [m for m in meses if not MES_OK.match(m)]
        if not meses or malos:
            raise ValueError(f"Meses inválidos: {malos or 'lista vacía'}. Usa AAAA-MM separados por comas.")
        return meses

    # TODO D1 · que NUNCA haya más de una instancia de esta tarea corriendo a la vez, y tope de 20 minutos por instancia.
    @task(___)
    def ingerir_mes(mes: str) -> dict:
        """Una instancia por mes."""
        return ejecutar_ingesta(mes)

    @task
    def resumen(resultados) -> None:
        for r in resultados:
            print(f"{r['mes']}: {r['subidos']} subidos · {r['omitidos']} omitidos")

    # TODO D2 · crea UNA tarea ingerir_mes por cada elemento de lo que devuelve listar_meses() y pásaselas a resumen.
    ___


taxi_city_recarga()
