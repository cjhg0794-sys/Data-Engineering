"""DAG semanal del e-commerce (un lote = una semana = el lunes de esa semana) (Airflow 3, TaskFlow): ingesta → calidad → transformación → reporte.

Cada tarea corre un script de la misión con SU entorno (`uv run`), así Airflow no necesita tus librerías.
Variables que Airflow debe heredar de la terminal que lo arrancó (las de tu .env): DELAB_BUCKET, AWS_PROFILE y, si tu
motor lo pide, DELAB_ATHENA_WG o DELAB_SNOW_CONN. El motor se elige con DELAB_TRANSFORM.
"""
import os
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

from airflow.sdk import dag, task

MISION = Path(os.environ.get("DELAB_MISION", Path(__file__).resolve().parents[1]))     # misiones/p05
TRANSFORM = os.environ.get("DELAB_TRANSFORM", "transform_polars.py")                   # transform_athena.py | transform_snowflake.py | transform_polars.py
ALERTAS = MISION / "alertas.log"


def correr(script: str, fecha: str) -> None:
    """Ejecuta un script de la misión para un día y hace fallar la tarea si el script falla (código distinto de 0)."""
    r = subprocess.run(["uv", "run", "python", script, "--date", fecha], cwd=MISION, capture_output=True, text=True)
    print(r.stdout)
    if r.returncode != 0:
        print(r.stderr)
        raise RuntimeError(f"{script} terminó con código {r.returncode}")


def avisar(context) -> None:
    """Alerta de fallo. Aquí escribe una línea en alertas.log; en una empresa sería un mensaje a Slack, correo o guardia."""
    ti = context["task_instance"]
    # TODO 1: añade (modo "a") una línea a ALERTAS con la hora, ti.dag_id, ti.task_id, context.get("run_id") y context.get("exception").
    raise NotImplementedError


@dag(
    dag_id="ecommerce_semanal",
    schedule="0 6 * * 1",
    start_date=datetime(2024, 1, 1),
    catchup=False,
    max_active_runs=1,
    # TODO 2: default_args con 2 reintentos, 1 minuto entre reintentos y `avisar` como on_failure_callback.
    default_args={},
    tags=["delab", "p05"],
)
def ecommerce_semanal():
    @task
    def ingestar(fecha: str) -> str:
        correr("ingest_ecommerce.py", fecha)
        return fecha

    @task(retries=0)          # un lote malo no mejora reintentando: que falle y avise
    def calidad(fecha: str) -> str:
        correr("quality.py", fecha)
        return fecha

    @task
    def transformar(fecha: str) -> str:
        correr(TRANSFORM, fecha)
        return fecha

    @task(retries=0)          # si las cuentas no cuadran, tampoco sirve reintentar
    def reportar(fecha: str) -> None:
        correr("report.py", fecha)

    # TODO 3: encadena las cuatro tareas en orden. Empieza con ingestar("{{ ds }}"): "{{ ds }}" es el día lógico de la
    #         ejecución, y cada tarea le pasa el día a la siguiente (viaja por XCom).
    raise NotImplementedError


ecommerce_semanal()
