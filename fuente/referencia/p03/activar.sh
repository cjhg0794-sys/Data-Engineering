# Uso (desde misiones/p03):   source ./activar.sh
# Prepara ESTA terminal: tus variables, el Python que tiene Airflow y la configuración local de Airflow.
# Hay que repetirlo en CADA terminal nueva que abras para esta misión.
set -a; source .env; set +a                                  # DELAB_BUCKET y AWS_PROFILE de esta misión
source .venv/bin/activate                                    # el Python donde instalaste Airflow
export AIRFLOW_HOME="$PWD/airflow_home"                      # base de datos, logs y configuración de Airflow: dentro de la misión
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags"                # dónde viven tus DAGs
export AIRFLOW__CORE__LOAD_EXAMPLES=False                    # sin los DAGs de ejemplo
export AIRFLOW__DAG_PROCESSOR__REFRESH_INTERVAL=15           # busca archivos de DAG nuevos cada 15 s (por defecto, cada 5 min)
export NO_PROXY="*"                                          # solo macOS: evita caídas al lanzar procesos hijos; en Linux no hace nada
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES               # solo macOS: mismo motivo; en Linux no hace nada
echo "Listo · AIRFLOW_HOME=$AIRFLOW_HOME · perfil de AWS=$AWS_PROFILE"
