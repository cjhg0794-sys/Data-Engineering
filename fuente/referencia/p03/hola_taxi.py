"""Tu primer DAG: tres tareas pequeñas para ver Airflow por dentro (Misión 03)."""
from __future__ import annotations

from datetime import datetime, timezone

from airflow.sdk import dag, task


@dag(
    dag_id="hola_taxi",
    schedule=None,                                    # sin calendario: solo corre cuando tú lo disparas
    start_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
    catchup=False,
    tags=["delab", "p03"],
)
def hola_taxi():
    @task
    def traer_meses() -> list[str]:
        return ["2024-01", "2024-02", "2024-03"]      # lo que una tarea devuelve queda guardado como XCom

    @task
    def contar(meses: list[str]) -> int:              # recibe el XCom de la tarea anterior
        print(f"Voy a procesar {len(meses)} meses: {meses}")
        return len(meses)

    @task
    def saludar(total: int) -> None:
        print(f"Hola, Taxi City: hoy toca ordenar {total} archivos mensuales.")

    saludar(contar(traer_meses()))                    # esta línea dibuja las flechas: traer_meses → contar → saludar


hola_taxi()
