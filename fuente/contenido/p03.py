# -*- coding: utf-8 -*-
"""Misión 03 · Airflow: orquesta Taxi City (Airflow 3, local, sin contenedores)."""
from pathlib import Path

REF = Path(__file__).resolve().parent.parent / "referencia" / "p03"


def ref(rel):
    return (REF / rel).read_text(encoding="utf-8").rstrip("\n")


HOLA = ref("hola_taxi.py")
ACTIVAR = ref("activar.sh")
POLICY = ref("policy.json")
TRUST = ref("trust.json")
SKEL_COMMON = ref("taxi_common_skeleton.py")
SKEL_MENSUAL = ref("taxi_city_mensual_skeleton.py")
SKEL_VERIFICAR = ref("taxi_city_verificar_skeleton.py")
SKEL_RECARGA = ref("taxi_city_recarga_skeleton.py")
VERIFICAR_RAW = ref("verificar_raw.py")

# ---------------------------------------------------------------------------- pistas (3 niveles)
H_A1 = r'''**TODO A1.** La función recibe el *contexto* de la ejecución: un diccionario con lo que Airflow sabe de ella. Necesitas dos claves: `params` (lo que alguien escribió al disparar a mano) y `data_interval_start` (cuándo empieza el periodo de datos).''', \
    r'''`contexto["params"].get("month")` está vacío si nadie lo escribió. `contexto["data_interval_start"]` es una fecha con hora: `.strftime("%Y-%m")` la convierte en `AAAA-MM`. Puede ser `None` en un disparo manual: ¿qué debes hacer entonces? Para validar usa `MES_OK.match(mes)`.''', \
    r'''```python archivo
manual = str((contexto.get("params") or {}).get("month") or "").strip()
if manual:
    mes = manual
else:
    inicio = contexto.get("data_interval_start")
    if inicio is None:
        raise ValueError("Esta ejecución no trae data interval: escribe el parámetro month (AAAA-MM).")
    mes = inicio.strftime("%Y-%m")
if not MES_OK.match(mes):
    raise ValueError(f"Mes inválido: {mes!r}. Usa el formato AAAA-MM.")
return mes
```'''

H_A2 = r'''**TODO A2.** `subprocess` quiere una **lista** de palabras (`["uv", "run", ...]`), no un texto largo. Y `uv run --project <carpeta>` ejecuta con el entorno de **esa** carpeta aunque estés en otra.''', \
    r'''Las piezas, en orden: `uv`, `run`, `--project`, la carpeta `P01`, `python`, el archivo `ingest.py` dentro de `P01`, `--months` y el mes. Los `Path` se pasan a texto con `str(...)`.''', \
    r'''```python archivo
return ["uv", "run", "--project", str(P01), "python", str(P01 / "ingest.py"), "--months", mes]
```'''

H_A3 = r'''**TODO A3.** Una alerta útil responde: ¿cuándo?, ¿qué DAG y qué tarea?, ¿qué error? La tarea llega en `contexto["task_instance"]` (con `.dag_id`, `.task_id` y `.run_id`) y el error en `contexto["exception"]`.''', \
    r'''Escribe **una línea JSON por alerta** con `json.dumps(registro)` y `open(ruta, "a")`: la `a` es *append*, añade al final sin borrar lo anterior. `ALERTAS.mkdir(parents=True, exist_ok=True)` crea la carpeta si falta. El webhook es opcional: envuélvelo en `try/except` para que una alerta caída no rompa nada.''', \
    r'''```python archivo
ti = contexto.get("task_instance")
registro = {
    "cuando": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "dag": getattr(ti, "dag_id", None),
    "tarea": getattr(ti, "task_id", None),
    "run_id": getattr(ti, "run_id", None),
    "error": str(contexto.get("exception", ""))[:500],
}
ALERTAS.mkdir(parents=True, exist_ok=True)
with open(ALERTAS / "alertas.log", "a", encoding="utf-8") as f:
    f.write(json.dumps(registro, ensure_ascii=False) + "\n")
```'''

H_B1 = r'''**TODO B1.** Un [[Cron expression|cron]] tiene 5 campos: minuto, hora, día del mes, mes y día de la semana. «El día 1 de cada mes a las 00:00» lleva ceros y unos donde importa y `*` donde no.''', \
    r'''`CronDataIntervalTimetable("<cron>", timezone="UTC")`; la clase ya está importada arriba. Un texto cron suelto (`schedule="0 0 1 * *"`) también programa, pero en Airflow 3 **no garantiza** un data interval como el que necesitas aquí: por eso usamos esta clase.''', \
    r'''```python archivo
schedule=CronDataIntervalTimetable("0 0 1 * *", timezone="UTC"),
```'''

H_B2 = r'''**TODO B2 y B3.** `catchup` es verdadero o falso y `max_active_runs` es un número. En `default_args` van los argumentos que heredan **todas** las tareas: `retries`, `retry_delay` (un `timedelta`) y `on_failure_callback`.''', \
    r'''`default_args={"retries": ..., "retry_delay": timedelta(seconds=...), "on_failure_callback": ...}`. El callback se pasa **sin paréntesis**: es la función, no el resultado de llamarla.''', \
    r'''```python archivo
catchup=False,
max_active_runs=1,
default_args={"retries": 2, "retry_delay": timedelta(seconds=20), "on_failure_callback": alerta_fallo},
```'''

H_B4 = r'''**TODO B4 y B5.** `@task(...)` acepta argumentos con nombre: busca `execution_timeout` (un `timedelta`) y `outlets` (una lista de assets). Para ordenar dos tareas se usa el operador `>>` («y después»).''', \
    r'''`outlets=[RAW_TLC]` le dice a Airflow: «cuando esta tarea termine bien, el dato `RAW_TLC` se actualizó». Y `esperar_fuente() >> ingerir()` dibuja la flecha entre las dos.''', \
    r'''```python archivo
@task(execution_timeout=timedelta(minutes=20), outlets=[RAW_TLC])
...
esperar_fuente() >> ingerir()
```'''

H_C1 = r'''**TODO C1.** En vez de un reloj, `schedule` también acepta una **lista de assets**: «corre cuando esos datos se actualicen».''', \
    r'''Ya importaste `RAW_TLC` arriba: es el mismo asset que declara como `outlets` la tarea `ingerir`. Ponlo dentro de una lista.''', \
    r'''```python archivo
schedule=[RAW_TLC],
```'''

H_D = r'''**TODO D1 y D2.** `max_active_tis_per_dag` limita cuántas instancias de **esa** tarea corren a la vez. `.expand(nombre=lista)` crea una instancia por cada elemento de la lista.''', \
    r'''`ingerir_mes.expand(mes=listar_meses())`: `mes` es el nombre del parámetro de la función `ingerir_mes`, y `listar_meses()` es la tarea que produce la lista (no escribas la lista a mano). El resultado se lo pasas a `resumen`.''', \
    r'''```python archivo
@task(max_active_tis_per_dag=1, execution_timeout=timedelta(minutes=20))
...
resumen(ingerir_mes.expand(mes=listar_meses()))
```'''

ADR = r'''# ADR-001 · Cómo se dispara el pipeline de Taxi City
- **Estado:** aceptada · **Fecha:** AAAA-MM-DD

## Contexto
(Qué pasa hoy, quién consume los datos, cuándo publica la fuente, qué tan grave es un retraso.)

## Opciones consideradas
- **A · Calendario (schedule).** …
- **B · Por dato nuevo (asset).** …
- **C · Disparo manual con parámetros.** …

## Decisión
Elijo **X** (y uso Y como respaldo) porque …  (cita lo que observaste: qué pasó cuando el dato llegó tarde, cuando se repitió un mes, cuando algo falló)

## Consecuencias
- (+) …
- (−) …

## Cuándo la revisaría
Cambiaría a **Z** si …  (la fuente publica a otra hora, aparecen más consumidores, el volumen crece, el equipo cambia)'''

RUNBOOK = r'''# Runbook · taxi_city_mensual
Para quien recibe la alerta de madrugada y NO escribió este DAG.

## 1. ¿Qué falló? (30 segundos)
- Mira `airflow_home/alertas/alertas.log`: la última línea dice DAG, tarea y error.
- En la web: Dags → taxi_city_mensual → la ejecución en rojo → la tarea → Logs.

## 2. Según la tarea
| Tarea | Causa probable | Qué hacer |
|---|---|---|
| esperar_fuente | La TLC aún no publicó el mes | … |
| ingerir | Sesión de AWS caducada / red / permisos | … |

## 3. ¿Es seguro repetir?
(Sí/No y por qué.)

## 4. Cómo repetir un mes pasado
(Pasos exactos en la web.)

## 5. A quién avisar y cuándo
(…)'''

PROYECTO = {
    "id": "p03",
    "estudiante": {
        "meta": {
            "verificado": "2026-12-14 (solo los datos; la API de Airflow no se ejecutó)",
            "versiones": [
                ["Apache Airflow", "3.x estable. El ejemplo usa `3.1.0`: confirma la última versión en la página oficial de instalación. Imports modernos desde `airflow.sdk`"],
                ["Python / uv", "Python 3.12 en un entorno virtual nuevo (`uv venv`) · `uv` 0.9+"],
                ["Sistema", "macOS o Linux. En **Windows**: WSL2 con Ubuntu (Airflow no corre directamente en Windows)"],
                ["Base de metadatos", "SQLite local en `airflow_home/`: sirve para aprender; en producción se usa PostgreSQL"],
                ["Datos", "Los de la Misión 01 (TLC · enero, febrero y marzo de 2024), traídos por **tu** `ingest.py`"],
                ["Costo", "Airflow local: 0 USD. AWS: centavos (≈ 160 MB en S3 mientras dure la misión)"],
            ],
        },
        "ticket": {
            "de": "Luis Mora · Operaciones de datos, Taxi City",
            "texto": """Ana quedó feliz con el lago de datos, pero hoy **alguien corre `ingest.py` a mano** cada mes… y a veces se le olvida.

Quiero que **corra solo el día 1**, que **me avise si falla**, que se pueda **repetir un mes pasado sin duplicar nada** y que otro proceso arranque **cuando llegue el dato**, no a una hora fija. Y que **tú puedas explicarme** cómo lo hace.""",
        },
        "aprender": [
            "[[DAG|DAGs]] con la [[TaskFlow API]] (`@dag`, `@task`) y cómo viajan los valores por [[XCom]]",
            "Programar por tiempo ([[Cron expression|cron]] y [[Data interval|data interval]]) o por datos ([[Asset|assets]])",
            "Reintentos, *timeouts*, alertas y [[Sensor|sensores]] cuando el archivo llega tarde",
            "[[Backfill|Backfills]] y [[Catchup]] seguros, porque la ingesta ya es [[Idempotency|idempotente]]",
            "*Dynamic task mapping*: una tarea por mes, creadas al ejecutar",
        ],
        "practicar": [
            "Escribir DAGs con `@dag` y `@task` y leer el *Grid* y los logs de cada tarea",
            "Preguntarte antes de cada backfill: «¿y si corre dos veces?»",
            "Romper una tarea a propósito y ver cómo reintenta y avisa",
            "Leer expresiones cron y el *data interval* de cada ejecución",
        ],
        "radar": ["Apache Airflow", "DAG", "TaskFlow API", "Asset", "Backfill", "Idempotency", "Sensor", "Orchestration", "Cron expression", "Catchup", "Data interval", "XCom"],
        "arquitectura": {
            "title": "Arquitectura de la Misión 03",
            "nodes": [
                {"id": "tlc", "label": "TLC (CloudFront)", "sub": "un archivo por mes", "kind": "src", "col": 0, "row": 0},
                {"id": "cal", "label": "Disparadores", "sub": "calendario · manual · asset", "kind": "src", "col": 0, "row": 1},
                {"id": "af", "label": "Airflow (local)", "sub": "scheduler · UI · metadatos", "kind": "ops", "col": 1, "row": 1},
                {"id": "mens", "label": "taxi_city_mensual", "sub": "sensor → ingerir", "kind": "proc", "col": 2, "row": 1},
                {"id": "rec", "label": "taxi_city_recarga", "sub": "una tarea por mes", "kind": "proc", "col": 2, "row": 0},
                {"id": "al", "label": "alertas.log", "sub": "si falla del todo", "kind": "ops", "col": 2, "row": 2},
                {"id": "ing", "label": "ingest.py (M01)", "sub": "idempotente", "kind": "proc", "col": 3, "row": 1},
                {"id": "iam", "label": "Rol IAM p03", "sub": "mínimo privilegio", "kind": "sec", "col": 3, "row": 0},
                {"id": "ver", "label": "taxi_city_verificar", "sub": "corre por asset", "kind": "proc", "col": 3, "row": 2},
                {"id": "s3", "label": "S3 · raw/", "sub": "tal como llega", "kind": "store", "col": 4, "row": 1},
            ],
            "edges": [["cal", "af", "dispara"], ["af", "mens", "ejecuta"], ["af", "rec"], ["mens", "ing", "llama"], ["rec", "ing"], ["tlc", "ing", "HEAD + GET"], ["iam", "ing", "assume role"], ["ing", "s3", "sube"], ["mens", "ver", "asset"], ["mens", "al", "si falla"], ["ver", "s3", "lee"]],
        },
        "datos": [
            {"nombre": "Viajes de taxis amarillos de NYC (TLC), enero–marzo de 2024", "url": "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet", "nota": "**No los descargas a mano**: los trae tu `ingest.py` de la Misión 01, ahora lanzado por Airflow. Cambia el mes en la URL (2024-02, 2024-03) si quieres comprobar que existen."},
        ],
        "preguntate": [
            "¿Qué decide Airflow y qué hace tu script? ¿Por qué **no** metemos la descarga dentro del DAG?",
            "La ejecución que corre el **1 de febrero**, ¿qué mes de datos representa? ¿Y la que corre el 1 de marzo?",
            "Si un reintento ocurre **después** de haber subido el archivo, ¿qué pasa? ¿Qué haría falta para que eso fuera un problema?",
            "Si la TLC publica el archivo **tarde**, ¿cómo esperas sin ocupar recursos? ¿Cuánto esperas antes de rendirte?",
            "A las 3 a.m. algo falla: ¿quién se entera, cómo y qué hace con lo que ve?",
            "¿Cuándo programarías por **calendario**, cuándo por **dato** y cuándo **a mano**?",
            "Si dos backfills (o un backfill y el calendario) corren a la vez, ¿qué los protege?",
            "Tu Airflow corre en tu computador: ¿qué pasa si lo apagas o si tu sesión de AWS caduca a mitad de una ejecución?",
        ],
        "misiones": [
            # ===================================================================== 0
            {"id": "wsl", "fase": "0 · Arranca y piensa primero", "titulo": "Solo Windows · abre Ubuntu con WSL2", "tiempo": "30 min", "bloques": [
                {"t": "txt", "md": "Airflow **no corre directamente en Windows**. En esta misión usarás **WSL2**: un Linux (Ubuntu) dentro de tu Windows. Desde aquí, «tu terminal» es la de **Ubuntu**, no Git Bash. **En macOS o Linux salta este paso.**"},
                {"t": "txt", "md": "**Paso 1 de 5 · Instala WSL.** Abre PowerShell **como administrador** (clic derecho → *Ejecutar como administrador*) y reinicia el computador si te lo pide."},
                {"t": "code", "lang": "powershell", "donde": "powershell", "titulo": "Instalar Ubuntu en WSL2", "code": "wsl --install -d Ubuntu"},
                {"t": "txt", "md": "**Paso 2 de 5 · Abre Ubuntu.** Desde el menú Inicio abre *Ubuntu* y crea un usuario y una contraseña de Linux (la contraseña no se ve al teclear). En VS Code instala la extensión **WSL** y abre *Terminal → New Terminal* con el perfil **Ubuntu (WSL)**."},
                {"t": "txt", "md": "**Paso 3 de 5 · Instala tus herramientas dentro de Ubuntu** (la Sala las instaló en Windows, no aquí). Cierra y vuelve a abrir la terminal al terminar."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "En la terminal de Ubuntu", "code": "sudo apt update && sudo apt install -y git curl unzip jq        # pide tu contraseña de Linux\ncurl -LsSf https://astral.sh/uv/install.sh | sh                 # instala uv\ncurl \"https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip\" -o awscliv2.zip\nunzip -q awscliv2.zip && sudo ./aws/install && rm -rf aws awscliv2.zip   # instala AWS CLI v2"},
                {"t": "txt", "md": "**Paso 4 de 5 · Reutiliza tu acceso a AWS.** Copia el archivo de configuración que creaste en la Sala (tu perfil SSO `admin`) e inicia sesión. Si `aws` dice *command not found*, no cerraste y reabriste la terminal."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Tu perfil de AWS dentro de Ubuntu", "code": "ls /mnt/c/Users                                              # busca tu nombre de usuario de Windows\nmkdir -p ~/.aws\ncp /mnt/c/Users/TU_USUARIO_WINDOWS/.aws/config ~/.aws/config   # reutiliza el perfil 'admin' de la Sala\naws sso login --profile admin --use-device-code              # muestra una dirección y un código: ábrela en tu navegador de Windows\naws sts get-caller-identity --profile admin                  # debe mostrar tu cuenta"},
                {"t": "txt", "md": "**Paso 5 de 5 · Trae tu repositorio** `de-lab` a Linux. La primera línea reutiliza tu inicio de sesión de GitHub de Windows (Git Credential Manager); si falla, usa `gh auth login` como en la Sala."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Clonar de-lab dentro de Ubuntu", "code": "git config --global credential.helper \"/mnt/c/Program\\ Files/Git/mingw64/bin/git-credential-manager.exe\"\ngit config --global user.name \"Tu Nombre\" && git config --global user.email \"tu@correo.com\"   # los mismos de la Sala\ngit clone https://github.com/TU_USUARIO/de-lab.git ~/de-lab\nls ~/de-lab/misiones/p01/ingest.py                           # debe existir: es tu ingesta de la Misión 01"},
                {"t": "check", "md": "`uv --version`, `aws --version` y `git --version` imprimen un número de versión, y el `ls` final muestra la ruta de `ingest.py`."},
                {"t": "warn", "md": "Trabaja **siempre dentro de Linux** (`~/de-lab`), nunca en `/mnt/c/...`: allí todo es mucho más lento y los permisos se mezclan.\n\nSi `ingest.py` no aparece, tu Misión 01 no se subió: haz `git push` desde Windows y vuelve a clonar. Si `wsl --install` pide *virtualización*, actívala en la BIOS."},
            ]},
            {"id": "arranque", "fase": "0 · Arranca y piensa primero", "titulo": "Arranque de sesión y carpeta de la misión", "tiempo": "10 min", "bloques": [
                {"t": "txt", "md": "Esta misión **orquesta tu `ingest.py` de la Misión 01**: tiene que estar funcionando en `~/de-lab/misiones/p01`. Si aún no lo tienes, termina primero esa parte de la Misión 01.\n\n**Airflow no procesa datos: decide cuándo corre cada cosa, en qué orden y qué hacer si algo falla.** Eso es [[Orchestration|orquestación]]."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Cada vez que te sientes a trabajar", "code": "cd ~/de-lab\naws sso login --profile admin     # se abre el navegador: confirma el inicio de sesión\nexport AWS_PROFILE=admin          # esta terminal usará el perfil admin (se olvida al cerrarla)\naws sts get-caller-identity       # debe mostrar tu cuenta; si falla, repite el login"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Solo la primera vez: la carpeta de esta misión", "code": "cd ~/de-lab\nmkdir -p misiones/p03/dags misiones/p03/docs     # dags/ = tus DAGs · docs/ = tus notas y evidencias\ncd misiones/p03\nls ../p01/ingest.py ../p01/pyproject.toml         # deben existir: son de la Misión 01"},
                {"t": "check", "md": "`get-caller-identity` muestra tu cuenta (12 dígitos) y el `ls` imprime las dos rutas sin errores."},
                {"t": "nota", "titulo": "Las siguientes sesiones", "md": "Después del Arranque entra con `cd ~/de-lab/misiones/p03`. Cuando ya tengas Airflow instalado, cada terminal nueva de esta misión empieza con `source ./activar.sh` (lo creas en el paso *Instala Airflow*)."},
            ]},
            {"id": "diseno", "fase": "0 · Arranca y piensa primero", "titulo": "Dibuja qué debe pasar solo (antes de instalar nada)", "tiempo": "15 min", "bloques": [
                {"t": "txt", "md": "Un orquestador se diseña con preguntas del tipo «¿y si…?». Responde **antes** de escribir código: así sabrás qué estás construyendo y cómo comprobarlo."},
                {"t": "tarea", "md": "Crea `docs/diseno.md` (en `~/de-lab/misiones/p03/`, con VS Code) y responde:\n\n1. **Dibuja** el flujo: *calendario → esperar al archivo → ingerir → verificar*. Una foto del dibujo sirve.\n2. La ejecución que corre el **1 de febrero**, ¿qué mes de datos debería ingerir? ¿Por qué ese y no febrero?\n3. Qué debe pasar en cada caso: (a) el archivo aún no existe, (b) la ingesta falla a mitad, (c) la misma ejecución corre dos veces, (d) tu computador está apagado el día 1.\n4. De lo que dibujaste, ¿qué es **orquestación** y qué es **procesamiento**? ¿Qué parte ya la hace tu `ingest.py`?"},
                {"t": "ask", "md": "¿Cuál de los cuatro casos de la pregunta 3 te preocupa **más**? ¿Qué decisión de diseño lo cubriría?"},
            ]},
            # ===================================================================== 1
            {"id": "base", "fase": "1 · Cimientos", "titulo": "Recrea la base: bucket y rol de esta misión", "tiempo": "30 min", "bloques": [
                {"t": "txt", "md": "El teardown de la Misión 01 borró su bucket y su rol, así que esta misión trae los suyos. Ya sabes **por qué** (bloqueo público, mínimo privilegio): aquí lo haces por **terminal**, mucho más rápido. `$BUCKET` es una variable de tu terminal; así no repites el nombre en cada comando."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "1 · El bucket (cambia las iniciales y los 4 números)", "code": "cd ~/de-lab/misiones/p03\nexport AWS_PROFILE=admin                      # estos comandos crean recursos: usa el perfil admin\nBUCKET=delab-p03-abc-4821                     # único en el mundo, en minúsculas: delab-p03-<iniciales>-<4 números>\naws s3api create-bucket --bucket \"$BUCKET\" --region us-east-1\naws s3api put-bucket-tagging --bucket \"$BUCKET\" --tagging 'TagSet=[{Key=project,Value=delab},{Key=pipeline,Value=p03}]'\naws s3api get-public-access-block --bucket \"$BUCKET\"     # las 4 opciones deben decir true\naws s3api get-bucket-encryption --bucket \"$BUCKET\"       # debe mostrar AES256 (SSE-S3)"},
                {"t": "nota", "titulo": "Seguro por defecto", "md": "Desde 2023, S3 crea los buckets nuevos con el acceso público **bloqueado** y con cifrado SSE-S3. Por eso aquí no los configuras: solo los **compruebas**. Si alguna opción de `get-public-access-block` dice `false`, deténte y pregunta."},
                {"t": "tarea", "md": "Guarda estas dos plantillas en `misiones/p03/` (con VS Code). La política es la misma de la Misión 01: solo `raw/`. El archivo `trust.json` dice **quién puede usar el rol**: tu propia cuenta.", "lang": "json", "donde": "archivo", "titulo": "policy.json", "code": POLICY},
                {"t": "code", "lang": "json", "donde": "archivo", "titulo": "trust.json", "code": TRUST},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "2 · Política y rol (reemplaza los textos TU-BUCKET y TU_CUENTA en las plantillas)", "code": "ACCOUNT=$(aws sts get-caller-identity --query Account --output text)    # tu número de cuenta\nsed -i.bak \"s/TU-BUCKET/$BUCKET/g\" policy.json && rm policy.json.bak\nsed -i.bak \"s/TU_CUENTA/$ACCOUNT/g\" trust.json && rm trust.json.bak\naws iam create-policy --policy-name delab-p03-ingest-policy --policy-document file://policy.json\naws iam create-role --role-name delab-p03-ingest-role --assume-role-policy-document file://trust.json\naws iam attach-role-policy --role-name delab-p03-ingest-role --policy-arn \"arn:aws:iam::${ACCOUNT}:policy/delab-p03-ingest-policy\""},
                {"t": "txt", "md": "Ahora el perfil de la CLI que **usará Airflow**: asume ese rol (sin llaves en disco) y tu `.env` le dice a tu script qué bucket y qué perfil usar. Pega el bloque **al final** de `~/.aws/config`, con tu número de cuenta."},
                {"t": "code", "lang": "ini", "donde": "archivo", "titulo": "Añade AL FINAL de ~/.aws/config (con tu número de cuenta)", "code": "[profile delab-p03]\nrole_arn = arn:aws:iam::TU_CUENTA:role/delab-p03-ingest-role\nsource_profile = admin\nregion = us-east-1"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "3 · Tu .env y las pruebas", "code": "printf 'DELAB_BUCKET=%s\\nAWS_PROFILE=delab-p03\\n' \"$BUCKET\" > .env     # .env ya está en tu .gitignore\ncat .env\naws sts get-caller-identity --profile delab-p03            # debe mostrar assumed-role/delab-p03-ingest-role\naws s3 ls s3://$BUCKET/ --profile delab-p03                  # vacío, pero sin error\naws s3 ls --profile delab-p03                                # ¡debe FALLAR con AccessDenied!"},
                {"t": "check", "md": "El `Arn` contiene `assumed-role/delab-p03-ingest-role/`, el `ls` del bucket no da error y el `ls` de todos los buckets da **AccessDenied**."},
                {"t": "warn", "md": "Si el rol no se deja asumir justo después de crearlo, espera unos 20 segundos y repite: IAM tarda un poco en propagarse. Si `sed` te deja `TU-BUCKET` sin cambiar, la variable `$BUCKET` está vacía: vuelve a ejecutar el primer bloque en **esta** terminal."},
                {"t": "cost", "md": "El bucket guardará ≈ 160 MB: **centavos** al mes. Airflow corre en tu computador: **0 USD**. Lo que no debes olvidar es el teardown del final."},
                {"t": "ask", "md": "¿Por qué el rol confía en `root` de **tu** cuenta y no en «todo el mundo»? ¿Y por qué Airflow usará `delab-p03` y no `admin`?"},
            ]},
            {"id": "instalar", "fase": "1 · Cimientos", "titulo": "Instala Airflow 3 en tu máquina (sin contenedores)", "tiempo": "35 min", "bloques": [
                {"t": "txt", "md": "Airflow se instala como una librería de Python, con una lista de versiones compatibles entre sí (*constraints*) que el proyecto publica. Lo meterás en un [[Virtual environment|entorno virtual]] **solo para esta misión**, y su base de datos y sus logs vivirán dentro de la carpeta (`airflow_home/`)."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "1 · Entorno virtual e instalación", "code": "cd ~/de-lab/misiones/p03\nuv venv --python 3.12                    # crea .venv con Python 3.12 (uv lo descarga si no lo tienes)\nAIRFLOW_VERSION=3.1.0                    # EJEMPLO: pon la última 3.x estable (mira la página de instalación)\nPYTHON_VERSION=3.12\n# uv pip usa el .venv de esta carpeta sin necesidad de activarlo\nuv pip install \"apache-airflow==${AIRFLOW_VERSION}\" \\\n  --constraint \"https://raw.githubusercontent.com/apache/airflow/constraints-${AIRFLOW_VERSION}/constraints-${PYTHON_VERSION}.txt\""},
                {"t": "txt", "md": "Para no repetir configuraciones en cada terminal, guarda este script. **`source ./activar.sh`** carga tu `.env`, activa el entorno y le dice a Airflow que trabaje dentro de esta carpeta. Si lo olvidas, Airflow creará su base de datos en `~/airflow` y verás cosas «que desaparecieron»."},
                {"t": "tarea", "md": "Guarda `activar.sh` en `misiones/p03/` (con VS Code).", "lang": "bash", "donde": "archivo", "titulo": "activar.sh", "code": ACTIVAR},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "2 · Que Git ignore lo de Airflow, y primera comprobación", "code": "cd ~/de-lab/misiones/p03\nprintf 'airflow_home/\\n.fallar_una_vez\\n' >> ~/de-lab/.gitignore     # la base y los logs de Airflow NO van a GitHub\nsource ./activar.sh\nairflow version                           # debe imprimir el número de versión"},
                {"t": "warn", "md": "`airflow_home/` guardará una **contraseña generada** y la base de datos de Airflow. Por eso va al `.gitignore` **antes** de tu primer commit de la misión."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "3 · Arráncalo todo (esta terminal queda ocupada: déjala abierta)", "code": "cd ~/de-lab/misiones/p03\nsource ./activar.sh\nairflow standalone      # base de datos + scheduler + procesador de DAGs + web, todo en uno"},
                {"t": "txt", "md": "La primera vez tarda 1–3 minutos. Cuando termine, la terminal imprime la dirección de la web y una **contraseña generada** para el usuario `admin` (busca una línea con *Password*; también queda en `airflow_home/simple_auth_manager_passwords.json.generated`). **Abre una SEGUNDA terminal** para todo lo demás y escribe en ella `cd ~/de-lab/misiones/p03` y `source ./activar.sh`."},
                {"t": "consola", "donde": "url", "titulo": "En el navegador: la web de Airflow (http://localhost:8080)", "pasos": [
                    "Abre **http://localhost:8080**. Usuario `admin` y la contraseña que imprimió la terminal.",
                    "En la página de inicio (*Home*) verás el estado de los componentes. En el menú de la izquierda abre **Dags**: debe estar vacía (aún no escribes ninguno).",
                    "Mira también el menú **Assets**: lo usarás más adelante. (Los nombres del menú pueden variar un poco entre versiones menores.)",
                ]},
                {"t": "check", "md": "La web carga con tu usuario `admin`, **Dags** está vacía y en la terminal de `airflow standalone` no hay errores en rojo que se repitan."},
                {"t": "warn", "md": "**Si algo falla:**\n\n- `Address already in use`: otro programa usa el puerto 8080. Ciérralo o arranca con otro puerto: `AIRFLOW__API__PORT=8081 airflow standalone`.\n- La instalación se queja de *constraints* o *no solution found*: revisa que `AIRFLOW_VERSION` exista y que `PYTHON_VERSION` coincida con tu `.venv` (3.12).\n- En macOS las tareas mueren con `SIGSEGV` o un mensaje sobre `fork()`: confirma que `activar.sh` tiene las dos líneas finales (`NO_PROXY` y `OBJC_DISABLE_INITIALIZE_FORK_SAFETY`) y reinicia.\n- No ves la contraseña: abre `airflow_home/simple_auth_manager_passwords.json.generated`."},
                {"t": "enlaces", "items": [
                    ["https://airflow.apache.org/docs/apache-airflow/stable/installation/installing-from-pypi.html", "Instalar Airflow desde PyPI (versión y constraints)"],
                    ["https://airflow.apache.org/docs/apache-airflow/stable/start.html", "Primeros pasos: standalone"],
                    ["https://docs.astral.sh/uv/", "Documentación de uv"],
                ]},
            ]},
            # ===================================================================== 2
            {"id": "hola", "fase": "2 · Tu primer DAG", "titulo": "Un DAG de juguete para leer la interfaz", "tiempo": "35 min", "bloques": [
                {"t": "txt", "md": "Un [[DAG]] es una **receta**: pasos (*tasks*) y flechas que dicen qué va antes. Cada vez que se cocina es un *run*. Con la [[TaskFlow API]] cada paso es una función con `@task`, y lo que devuelve viaja al siguiente por [[XCom]], como una nota pasada de mano en mano. Antes de tocar datos reales, aprende a **leer** la interfaz."},
                {"t": "tarea", "md": "Guarda este archivo como `dags/hola_taxi.py` (con VS Code, dentro de `misiones/p03/`). Léelo antes de ejecutarlo: ¿qué orden crees que seguirán las tres tareas?", "lang": "python", "donde": "archivo", "titulo": "dags/hola_taxi.py", "code": HOLA},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "En la SEGUNDA terminal (con source ./activar.sh hecho)", "code": "airflow dags list-import-errors   # si algo está mal escrito, el error aparece aquí\nairflow dags list                 # los DAGs que Airflow encontró (puede tardar hasta ≈ 1 minuto)\nairflow dags test hola_taxi       # corre el DAG entero en tu terminal, sin web ni calendario"},
                {"t": "consola", "donde": "url", "titulo": "En la web de Airflow (http://localhost:8080)", "pasos": [
                    "**Dags** → abre `hola_taxi`. Los DAG **nacen en pausa**: activa el interruptor junto al nombre (si no, una ejecución disparada se queda en *queued*).",
                    "Pulsa **Trigger** (arriba a la derecha) y confirma.",
                    "En el **Grid**: una columna por ejecución y un cuadro por tarea. Verde = éxito, rojo = falló; los tonos intermedios son esperas o reintentos.",
                    "Haz clic en el cuadro de `contar` → **Logs**: busca «Voy a procesar 3 meses».",
                    "En esa misma tarea abre **XCom**: verás el valor `3`. En `traer_meses`, la lista de meses.",
                    "Abre la vista de **grafo (Graph)**: las flechas son las que dibuja la línea `saludar(contar(traer_meses()))`.",
                ]},
                {"t": "check", "md": "Los tres cuadros están en verde, el log de `saludar` dice «hoy toca ordenar 3 archivos mensuales» y el XCom de `traer_meses` es la lista de tres meses. `airflow dags test` termina sin errores."},
                {"t": "tarea", "md": "**Rómpelo y léelo.**\n\n1. En `contar`, añade `raise ValueError(\"a propósito\")` antes del `return`, guarda y dispara otra ejecución (espera ≈ 30 s a que Airflow relea el archivo). ¿Qué color toma `contar`? ¿Qué pasa con `saludar`? ¿Qué dice el log?\n2. Quita el error.\n3. En `docs/airflow-notas.md` explica con **tus palabras**: DAG, task, run, XCom y para qué sirve el Grid."},
                {"t": "ask", "md": "Si `saludar` necesita el resultado de `contar`, ¿qué dibuja esa dependencia: tu código, el orden del archivo o el nombre de las funciones?"},
            ]},
            # ===================================================================== 3
            {"id": "mensual", "fase": "3 · El DAG de Taxi City", "titulo": "Escribe taxi_city_mensual: calendario, sensor e ingesta", "tiempo": "70 min", "bloques": [
                {"t": "txt", "md": "Ahora el DAG real. Una ejecución **por mes**, y cada una ingiere el mes con que **empieza su [[Data interval|data interval]]**: el periodo de datos que esa ejecución representa. La ejecución corre *cuando el periodo termina*, porque los datos de enero solo están completos el 1 de febrero."},
                {"t": "tabla", "cols": ["La ejecución corre el…", "Su data interval", "Mes que ingiere"], "filas": [
                    ["1 de febrero de 2024, 00:00", "1 ene → 1 feb", "2024-01"],
                    ["1 de marzo de 2024, 00:00", "1 feb → 1 mar", "2024-02"],
                    ["1 de abril de 2024, 00:00", "1 mar → 1 abr", "2024-03"],
                ]},
                {"t": "txt", "md": "**Dos archivos.** `taxi_common.py` tiene las piezas normales de Python (leer `.env`, elegir el mes, llamar a tu `ingest.py`, la alerta). `taxi_city_mensual.py` solo describe **cuándo y en qué orden**. Orquestar es eso: el DAG no descarga nada, **llama** a tu script. Completa primero las piezas comunes."},
                {"t": "tarea", "md": "Guarda este archivo como `dags/taxi_common.py` y **completa los 3 TODO** (A1, A2 y A3). El resto ya está hecho: léelo, porque lo vas a necesitar para explicarlo.", "lang": "python", "donde": "archivo", "titulo": "dags/taxi_common.py (esqueleto)", "code": SKEL_COMMON},
                {"t": "hint", "niveles": list(H_A1)},
                {"t": "hint", "niveles": list(H_A2)},
                {"t": "hint", "niveles": list(H_A3)},
                {"t": "tarea", "md": "Guarda este otro como `dags/taxi_city_mensual.py` y **completa los 5 TODO** (B1 a B5). Aquí está el corazón de la orquestación: calendario, reintentos, sensor, alerta y el asset que produce.", "lang": "python", "donde": "archivo", "titulo": "dags/taxi_city_mensual.py (esqueleto)", "code": SKEL_MENSUAL},
                {"t": "hint", "niveles": list(H_B1)},
                {"t": "hint", "niveles": list(H_B2)},
                {"t": "hint", "niveles": list(H_B4)},
                {"t": "nota", "titulo": "Por qué `end_date`, `catchup=False` y el DAG en pausa", "md": "Los datos del curso llegan hasta marzo de 2024. Sin `end_date`, al activar el DAG Airflow intentaría ingerir **el mes más reciente que ya terminó** (un archivo que la TLC aún no publicó) y el sensor se pasaría esperando. Con `end_date` no se crea **ninguna** ejecución programada: tú las disparas a mano o con un backfill, que es justo lo que practicarás."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Que Airflow lo encuentre", "code": "airflow dags list-import-errors     # debe decir que no hay errores\nairflow dags list | grep taxi        # debe aparecer taxi_city_mensual"},
                {"t": "consola", "donde": "url", "titulo": "Tu primera ejecución real (http://localhost:8080)", "pasos": [
                    "**Dags** → `taxi_city_mensual` (con la etiqueta `p03`). Activa el interruptor de pausa.",
                    "**Trigger** → ejecución única (*Single Run*). En el formulario escribe el parámetro `month` = `2024-01` y confirma.",
                    "Mira el **Grid**: primero `esperar_fuente` (comprueba que la TLC publicó el archivo), luego `ingerir`.",
                    "En los **Logs** de `ingerir` debes ver las líneas de tu `ingest.py`: tres fuentes subidas (viajes de enero, zonas y clima).",
                    "En la pestaña **XCom** de `ingerir` está el resumen que devolvió la función.",
                ]},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Comprueba qué quedó en S3", "code": "aws s3 ls s3://$DELAB_BUCKET/raw/ --recursive --human-readable --summarize"},
                {"t": "check", "md": "Las dos tareas están en verde y el listado muestra **Total Objects: 3** (el Parquet de enero, las zonas y el clima), con el archivo de enero de **49 961 641 bytes** (≈ 47,6 MiB)."},
                {"t": "warn", "md": "**Si algo falla:**\n\n- El DAG no aparece: `airflow dags list-import-errors` dice por qué (casi siempre un TODO sin completar o un nombre mal escrito). Los archivos nuevos tardan hasta ≈ 15 s en detectarse.\n- La ejecución se queda en *queued*: el interruptor de pausa sigue apagado.\n- `ingerir` falla con *No such file* o *uv*: revisa que `~/de-lab/misiones/p01/ingest.py` exista y que `uv` esté en tu PATH.\n- `AccessDenied` desde `ingest.py`: tu `.env` debe decir `AWS_PROFILE=delab-p03` y el bucket de **esta** misión.\n- Si al activar el DAG aparece sola una ejecución de un mes reciente, el sensor esperará 2 minutos y fallará: es la carta de presentación de un archivo que aún no existe. Bórrala o ignórala.\n- Airflow rechaza el disparo manual con un error sobre fechas y `end_date`: en tu versión `end_date` también limita los disparos manuales. Quita esa línea del DAG, guarda y acepta el efecto anterior (una ejecución reciente que falla): es un buen ejercicio de lectura de alertas."},
                {"t": "enlaces", "items": [
                    ["https://airflow.apache.org/docs/apache-airflow/stable/tutorial/taskflow.html", "Tutorial de la TaskFlow API"],
                    ["https://airflow.apache.org/docs/apache-airflow/stable/authoring-and-scheduling/timetable.html", "Timetables y data interval"],
                    ["https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/sensors.html", "Sensores"],
                ]},
                {"t": "ask", "md": "¿Qué pasaría con tus datos si cambiaras `ingerir` para usar la **fecha de hoy** en vez del data interval? Piensa en un backfill de enero hecho en mayo."},
            ]},
            {"id": "dos-veces", "fase": "3 · El DAG de Taxi City", "titulo": "Repítelo: la misma ejecución, dos veces", "tiempo": "25 min", "bloques": [
                {"t": "txt", "md": "Un orquestador **repite cosas**: reintentos, doble clic, backfills. Todo eso es seguro solo si la tarea es [[Idempotency|idempotente]]. Tu `ingest.py` ya lo es. Ahora lo **demuestras desde Airflow**."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "1 · Antes: anota cómo está enero en S3", "code": "aws s3api head-object --bucket \"$DELAB_BUCKET\" --key raw/tlc_trips/year=2024/month=01/yellow_tripdata_2024-01.parquet --query '{Modificado: LastModified, Bytes: ContentLength, Huella: Metadata}'"},
                {"t": "consola", "donde": "url", "titulo": "2 · Dispáralo otra vez (http://localhost:8080)", "pasos": [
                    "`taxi_city_mensual` → **Trigger** → `month` = `2024-01`. Es **exactamente** la misma ejecución de antes.",
                    "Abre los **Logs** de `ingerir`: cada una de las tres fuentes debe decir que ya estaba con la misma huella y que la omite.",
                    "Dispara **dos ejecuciones seguidas, rápido**. ¿Corren a la vez o una espera a la otra? Mira el estado de la segunda y relaciónalo con `max_active_runs=1`.",
                ]},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "3 · Después: repite el comando del paso 1 y compara", "code": "aws s3api head-object --bucket \"$DELAB_BUCKET\" --key raw/tlc_trips/year=2024/month=01/yellow_tripdata_2024-01.parquet --query '{Modificado: LastModified, Bytes: ContentLength, Huella: Metadata}'\naws s3 ls s3://$DELAB_BUCKET/raw/ --recursive --summarize | tail -2     # los dos últimos renglones: total de objetos y de bytes"},
                {"t": "check", "md": "La fecha `Modificado` es **idéntica** antes y después, `Bytes` sigue en 49961641 y el total sigue en **3 objetos**. Los logs de la segunda ejecución dicen «omito» para las tres fuentes."},
                {"t": "tarea", "md": "Crea `docs/idempotencia.md` y deja como **evidencia**: la salida del paso 1, la del paso 3, un fragmento del log con «omito» y tu explicación de **cuál de las dos piezas** hace idempotente a este pipeline: ¿Airflow, `ingest.py` o ambos? ¿Qué pasaría si `ingest.py` sobrescribiera siempre?"},
                {"t": "ask", "md": "Si un reintento ocurre **después** de que `ingest.py` subió el archivo pero **antes** de que Airflow marque la tarea como exitosa, ¿qué pasa? ¿Por qué eso no es un problema aquí?"},
            ]},
            # ===================================================================== 4
            {"id": "fallos", "fase": "4 · Cuando algo falla", "titulo": "Rompe cosas a propósito: reintentos, sensor y alerta", "tiempo": "40 min", "bloques": [
                {"t": "txt", "md": "Un pipeline no se mide cuando todo sale bien. Provocarás tres fallos distintos y mirarás qué hace Airflow en cada uno. Tu DAG ya trae las piezas: `retries=2` con 20 s de espera, un `execution_timeout`, un **sensor** que espera la fuente y la alerta que escribiste."},
                {"t": "txt", "md": "**Prueba A · un fallo que se arregla solo.** Crear el archivo `.fallar_una_vez` hace que `ingerir` falle **una vez** (lo borra y lanza un error). El reintento ya no lo encuentra."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "A · Prepara el fallo", "code": "cd ~/de-lab/misiones/p03\ntouch .fallar_una_vez        # ingerir fallará UNA vez"},
                {"t": "consola", "donde": "url", "titulo": "A · Dispara el mes de febrero (http://localhost:8080)", "pasos": [
                    "`taxi_city_mensual` → **Trigger** → `month` = `2024-02`.",
                    "Mira `ingerir`: el primer intento falla y la tarea queda esperando para reintentar (≈ 20 s); luego el segundo intento termina bien.",
                    "En **Logs** cambia entre el *intento 1* y el *intento 2*. El primero muestra «Fallo de prueba a propósito».",
                ]},
                {"t": "check", "md": "El intento 1 falló, el intento 2 pasó, `.fallar_una_vez` ya no existe y `airflow_home/alertas/alertas.log` **sigue sin líneas nuevas**: la alerta salta solo cuando se acaban los reintentos."},
                {"t": "txt", "md": "**Prueba B · la fuente no llega.** El mes `2099-01` no existe en la TLC: el sensor consulta cada 30 s durante 2 minutos y se rinde. Es el caso «el archivo llega tarde», pero llevado al extremo."},
                {"t": "consola", "donde": "url", "titulo": "B · Dispara un mes imposible (http://localhost:8080)", "pasos": [
                    "`taxi_city_mensual` → **Trigger** → `month` = `2099-01`.",
                    "`esperar_fuente` queda en estado de espera entre consultas (modo *reschedule*: no ocupa un hueco mientras espera). Tras ≈ 2 minutos falla por *timeout* y `ingerir` queda como *upstream failed* (nunca llegó a correr).",
                ]},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "B · Lee la alerta", "code": "cat airflow_home/alertas/alertas.log      # una línea JSON por tarea que falló del todo"},
                {"t": "txt", "md": "**Prueba C · fallo definitivo con reintentos.** Si tu sesión o tu perfil de AWS fallan, `ingest.py` falla siempre. Rompe el perfil en `.env` y mira cómo Airflow agota los intentos."},
                {"t": "tarea", "md": "En `.env` cambia `AWS_PROFILE=delab-p03` por `AWS_PROFILE=no-existe` (guarda). Dispara `month` = `2024-03`. Observa: ¿cuántos intentos hace `ingerir`? ¿Cuánto tarda entre ellos? ¿Cuándo aparece la línea en `alertas.log`?\n\n**Vuelve a poner `AWS_PROFILE=delab-p03`** al terminar y comprueba con un disparo que todo vuelve a funcionar."},
                {"t": "tarea", "md": "Crea `docs/fallos.md` con una tabla: **Caso · Qué rompí · Intentos · Estado final · ¿Sonó la alerta? · Qué aprendí**. Una fila por prueba (A, B y C)."},
                {"t": "warn", "md": "Reintentar es seguro **solo porque** `ingest.py` es idempotente. Airflow **no deshace** lo que una tarea alcanzó a hacer: si `ingest.py` insertara filas sin cuidado, cada reintento las duplicaría."},
                {"t": "nota", "titulo": "Alertas reales", "md": "En equipos reales la alerta llega por correo (necesita un servidor SMTP), Slack o Teams (un *webhook*) o a un sistema de guardias. Aquí basta el archivo `alertas.log`; si quieres, añade `ALERTA_WEBHOOK_URL=` a tu `.env` con un webhook de prueba y tu callback también avisará allí. No montes un servidor de correo para esta misión."},
                {"t": "ask", "md": "¿Cuántos reintentos y cuánta espera tienen sentido para una descarga? ¿Y para una tarea que **cobra dinero** cada vez que corre? Piensa en [[Exponential backoff|espera creciente]]."},
            ]},
            # ===================================================================== 5
            {"id": "backfill", "fase": "5 · Repetir el pasado", "titulo": "Backfill de tres meses sin duplicar nada", "tiempo": "40 min", "bloques": [
                {"t": "txt", "md": "Un [[Backfill|backfill]] ejecuta el DAG para **fechas pasadas**: porque el DAG es nuevo o porque corregiste algo. Es seguro porque cada ejecución conoce **su** mes (el data interval) y la ingesta es idempotente. No lo confundas con [[Catchup|catchup]]: ese es Airflow poniéndose al día **solo**; el backfill lo pides tú, a propósito."},
                {"t": "consola", "donde": "url", "titulo": "Lanza el backfill (http://localhost:8080)", "pasos": [
                    "`taxi_city_mensual` → desplegable junto a **Trigger** → **Backfill**.",
                    "Rango de fechas: desde `2024-01-01` hasta `2024-03-31`. Comportamiento de reproceso: el que **solo crea las ejecuciones que faltan** (*Missing runs*).",
                    "Confirma. En el **Grid** deben aparecer tres ejecuciones (una por mes), **de una en una** gracias a `max_active_runs=1`.",
                    "Abre cada ejecución: mira su *data interval* y, en los logs de `ingerir`, qué mes procesó. Enero debe decir «omito» (ya lo tenías) y febrero también si hiciste la prueba A; marzo sube su archivo.",
                    "Si Airflow dice que el DAG está en pausa, activa el interruptor: como el DAG tiene `end_date`, no se crearán ejecuciones extra.",
                ]},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Lo mismo por terminal (alternativa; si tu versión usa otros nombres: airflow backfill create --help)", "code": "airflow backfill create --dag-id taxi_city_mensual --from-date 2024-01-01 --to-date 2024-03-31 --reprocess-behavior none"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Verifica S3", "code": "aws s3 ls s3://$DELAB_BUCKET/raw/ --recursive --human-readable --summarize\naws s3api head-object --bucket \"$DELAB_BUCKET\" --key raw/tlc_trips/year=2024/month=01/yellow_tripdata_2024-01.parquet --query '{Modificado: LastModified, Bytes: ContentLength}'"},
                {"t": "check", "md": "El listado muestra **Total Objects: 5** (tres meses de viajes, zonas y clima) y un total cercano a **160 MB**. La fecha `Modificado` de enero es la **misma** que anotaste en *Repítelo*: el backfill no lo tocó."},
                {"t": "consola", "donde": "url", "titulo": "Ahora el experimento difícil: repetirlo TODO", "pasos": [
                    "Lanza el **mismo backfill otra vez**, pero con el comportamiento de reproceso que repite **todas** las ejecuciones (*All runs*).",
                    "Los tres meses se ejecutan de nuevo. Mira los logs: las tres fuentes de cada mes dicen «omito».",
                    "Repite el comando `head-object` y el `ls --summarize`: ni un byte, ni una fecha, ni un objeto cambió.",
                ]},
                {"t": "tarea", "md": "Crea `docs/backfill.md`: qué hiciste, qué viste en cada ejecución, y **tres frases** respondiendo: ¿por qué repetir todo fue seguro?, ¿qué habría pasado si `ingest.py` añadiera la fecha de hoy al nombre del archivo?, ¿qué te dice un backfill sobre cómo debe diseñarse cada tarea?"},
                {"t": "tarea", "md": "**Experimento opcional · catchup.** Copia `taxi_city_mensual.py` como `dags/taxi_city_catchup.py`, cambia el `dag_id` a `taxi_city_catchup` y `catchup=False` por `catchup=True`. Cuando aparezca, actívalo y cuenta cuántas ejecuciones se crean **solas** (se espera una por mes: tres). Después **borra el archivo** y pausa el DAG."},
                {"t": "enlaces", "items": [
                    ["https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/backfill.html", "Backfill en Airflow 3"],
                ]},
                {"t": "ask", "md": "Si en vez de tres meses fueran **tres años** de datos diarios, ¿qué límites pondrías al backfill (ejecuciones simultáneas, ventanas del día, costo)?"},
            ]},
            # ===================================================================== 6
            {"id": "assets", "fase": "6 · Por dato y en abanico", "titulo": "Assets: un DAG que arranca cuando llega el dato", "tiempo": "45 min", "bloques": [
                {"t": "txt", "md": "Hasta ahora el reloj decide cuándo corre cada cosa. Con [[Asset|assets]] lo decide el **dato**: «avísame cuando llegue una carta» en vez de «mira el buzón a las 9». Tu `ingerir` ya declara que **produce** `RAW_TLC`; ahora crearás un segundo DAG que lo **consume**: corre solo, justo después, sin reloj."},
                {"t": "tarea", "md": "Guarda este script en `misiones/p03/` (**no** dentro de `dags/`). No hace falta escribirlo: lista lo que hay en S3 y compara los tamaños con los de la Misión 01. Corre con el entorno de tu Misión 01, que ya tiene `boto3`.", "lang": "python", "donde": "archivo", "titulo": "verificar_raw.py (cópialo tal cual)", "code": VERIFICAR_RAW},
                {"t": "tarea", "md": "Guarda este DAG como `dags/taxi_city_verificar.py` y **completa el TODO C1**.", "lang": "python", "donde": "archivo", "titulo": "dags/taxi_city_verificar.py (esqueleto)", "code": SKEL_VERIFICAR},
                {"t": "hint", "niveles": list(H_C1)},
                {"t": "consola", "donde": "url", "titulo": "Mira el asset (http://localhost:8080)", "pasos": [
                    "Menú **Assets**: debe aparecer `taxi_city_raw_tlc`, con una flecha desde `taxi_city_mensual` (productor) hacia `taxi_city_verificar` (consumidor).",
                    "Activa el interruptor de `taxi_city_verificar`. **No lo dispares a mano.**",
                    "Dispara `taxi_city_mensual` con `month` = `2024-03` (ya existe en S3, así que no sube nada nuevo).",
                    "Cuando `ingerir` termine, aparece **sola** una ejecución de `taxi_city_verificar`. Ábrela: en su detalle verás que la disparó un *asset*, no un usuario ni un reloj.",
                    "En los **Logs** de `verificar` está el resumen en JSON: cuántos archivos hay, qué meses reconoció y la lista de `problemas`.",
                ]},
                {"t": "check", "md": "`taxi_city_verificar` corrió sin que lo dispararas y su resumen muestra **3 archivos**, los **3 meses** reconocidos y `problemas` vacío. En la página del asset ves los eventos con la hora de cada actualización."},
                {"t": "tarea", "md": "Crea `docs/assets.md`: dibuja o describe qué DAG produce, cuál consume y qué cambió **sin tocar** el calendario. Responde: la ingesta de marzo **omitió** todo porque nada cambió, ¿y aun así el consumidor corrió? ¿Te parece bien? ¿Cómo lo evitarías?"},
                {"t": "enlaces", "items": [
                    ["https://airflow.apache.org/docs/apache-airflow/stable/authoring-and-scheduling/asset-scheduling.html", "Programar con assets"],
                ]},
                {"t": "ask", "md": "¿Qué pasaría con `taxi_city_verificar` si dos DAGs distintos produjeran `RAW_TLC`? ¿Y si tuviera que esperar **dos** assets a la vez?"},
            ]},
            {"id": "mapping", "fase": "6 · Por dato y en abanico", "titulo": "Dynamic task mapping: una tarea por mes", "tiempo": "35 min", "bloques": [
                {"t": "txt", "md": "A veces no sabes de antemano **cuántas** tareas necesitas: hoy tres meses, mañana veinte. El *dynamic task mapping* crea una tarea por cada elemento de una lista **al ejecutar**. Es como pedir «una caja por mes» sin saber cuántos meses habrá."},
                {"t": "tarea", "md": "Guarda este DAG como `dags/taxi_city_recarga.py` y **completa los 2 TODO** (D1 y D2).", "lang": "python", "donde": "archivo", "titulo": "dags/taxi_city_recarga.py (esqueleto)", "code": SKEL_RECARGA},
                {"t": "hint", "niveles": list(H_D)},
                {"t": "consola", "donde": "url", "titulo": "Dispáralo y míralo (http://localhost:8080)", "pasos": [
                    "`taxi_city_recarga` → interruptor de pausa activo → **Trigger** con los valores por defecto (`2024-01,2024-02,2024-03`).",
                    "En el **Grid**, `ingerir_mes` aparece **una sola vez con un número entre corchetes**: son las instancias mapeadas (`[0]`, `[1]`, `[2]`). Despliégalas.",
                    "Corren una a la vez por `max_active_tis_per_dag=1`. Abre los logs de cada una: todas dicen «omito» porque ya está todo en S3.",
                    "Los **Logs** de `resumen` imprimen una línea por mes.",
                ]},
                {"t": "tarea", "md": "**Dos pruebas más** (anota qué pasa en `docs/mapping.md`):\n\n1. `months` = `2024-01,2024-13`: ¿cuántas tareas mapeadas se crean? ¿Quién falla y por qué conviene que falle **antes** de mapear?\n2. `months` = `2024-01,2024-01,2024-02`: ¿cuántas se crean? ¿Qué parte del código evita el duplicado?"},
                {"t": "check", "md": "Con los valores por defecto ves **3** instancias mapeadas en verde y `resumen` imprime tres líneas. Con `2024-13` falla `listar_meses` y **no** se crea ninguna instancia; la alerta queda en `alertas.log`."},
                {"t": "tarea", "md": "**Opcional · solo si ya hiciste la Misión 02 (Snowflake).** Añade al final de `taxi_city_mensual` una tarea `cargar_snowflake` que dependa de `ingerir` y lance **tu** carga a Snowflake (tu script o tu `COPY INTO` de la Misión 02). Escribe en `docs/snowflake-opcional.md`: si Snowflake falla pero S3 ya tiene el archivo, ¿se repite la ingesta al reintentar solo esa tarea? ¿Qué te enseña eso sobre separar tareas? Si aún no haces la Misión 02, **sáltalo**: no hace falta para completar esta."},
                {"t": "enlaces", "items": [
                    ["https://airflow.apache.org/docs/apache-airflow/stable/authoring-and-scheduling/dynamic-task-mapping.html", "Dynamic task mapping"],
                ]},
                {"t": "ask", "md": "Quitar `max_active_tis_per_dag=1` haría las tres tareas **en paralelo**. ¿Qué podría salir mal al subir las zonas y el clima a la vez? ¿Y con la base de datos local de Airflow?"},
            ]},
            # ===================================================================== 7
            {"id": "docs", "fase": "7 · Cierra bien", "titulo": "README, ADR, runbook y commits", "tiempo": "25 min", "bloques": [
                {"t": "txt", "md": "Quien opere tu DAG a las 3 a.m. no estuvo en tu cabeza. Déjale **qué hace, cómo se repara y por qué se disparó así**."},
                {"t": "tarea", "md": "Crea o completa:\n\n- `README.md` de la misión: qué hace, cómo arrancarlo (los comandos exactos, desde `source ./activar.sh`), el diagrama y tus evidencias (`docs/`).\n- `docs/adr-001-disparo.md` con la plantilla de abajo, usando **lo que observaste** al disparar de las tres formas.\n- `docs/runbook.md` con la plantilla del siguiente bloque.\n- Un historial de commits con **mensajes que expliquen el porqué** (al menos 8).", "lang": "markdown", "donde": "archivo", "titulo": "Plantilla ADR", "code": ADR},
                {"t": "code", "lang": "markdown", "donde": "archivo", "titulo": "Plantilla del runbook (docs/runbook.md)", "code": RUNBOOK},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Guarda tu avance (sin secretos)", "code": "cd ~/de-lab\ngit add .gitignore misiones/p03 && git status      # NO deben aparecer airflow_home/, .env, .venv/ ni .fallar_una_vez\ngit commit -m \"P03: DAGs de Taxi City (mensual, verificar por asset, recarga mapeada) con reintentos y alertas\"\ngit push"},
                {"t": "check", "md": "`git status` **no** lista `airflow_home/`, `.env` ni `.venv/`; `git log --oneline` cuenta la historia de tu misión; el README permite a otra persona arrancar Airflow sin preguntarte."},
                {"t": "warn", "md": "Si `git status` muestra `airflow_home/`, **no hagas commit**: revisa que `~/de-lab/.gitignore` tenga esa línea. Allí vive una contraseña generada."},
            ]},
        ],
        "decision": {
            "titulo": "¿Cómo se dispara el pipeline?",
            "contexto": "Las tres formas **funcionan**. La pregunta es cuál elegirías **para quién, con qué fuente y con qué riesgo**. Responde con lo que **observaste**, no con opiniones.",
            "opciones": [
                {"id": "A", "nombre": "Por calendario (schedule)", "desc": "El DAG corre el día 1 de cada mes a las 00:00 y procesa el data interval que acaba de terminar.", "pros": "Predecible y fácil de explicar; cada ejecución conoce su mes; se integra con backfill y catchup.", "contras": "No sabe si el dato ya llegó (necesita un sensor); si la fuente publica tarde, esperas o fallas; corre aunque no haya nada nuevo."},
                {"id": "B", "nombre": "Por dato nuevo (asset / evento)", "desc": "Un DAG arranca cuando otro declara que actualizó un dato, sin reloj.", "pros": "Corre justo cuando hace falta; muestra las dependencias entre pipelines; evita esperas inútiles.", "contras": "Depende de que el productor avise bien (incluso si no cambió nada); más difícil de razonar sobre «cuándo» corre; requiere que el productor viva en Airflow."},
                {"id": "C", "nombre": "Disparo manual con parámetros", "desc": "Una persona (o un sistema externo) lanza el DAG indicando el mes u otros parámetros.", "pros": "Control total y útil para correcciones y recargas; ideal para casos excepcionales.", "contras": "Depende de que alguien se acuerde; no deja la operación «solo»; el parámetro mal escrito es un error humano."},
            ],
            "instruccion": "Con lo que hiciste en los pasos anteriores (disparos manuales, backfill, assets y recarga), rellena la ficha con **observaciones tuyas**. Si una celda no aplica, escribe `n/a` y explica por qué en tu ADR.",
            "filas": [
                "Quién o qué decide **cuándo** corre",
                "Qué pasa si el dato llega **tarde**",
                "Qué pasa si corre **dos veces** (¿duplica?)",
                "Cómo **repites enero** sin tocar los demás meses",
                "Qué ves en la web (Grid, Assets, parámetros) y qué te falta ver",
                "Qué pasa si **tu computador está apagado** o la sesión de AWS caduca",
                "Costo de esperar (sensor, ocupar un hueco) y de equivocarse",
                "Tu veredicto en una frase",
            ],
        },
        "cierre": {
            "entrega": [
                "**Airflow 3 local y reproducible:** entorno nuevo con *constraints*, `activar.sh` y `airflow_home/` fuera de Git.",
                "**Base propia:** bucket y rol de mínimo privilegio para `delab-p03`, con pruebas de lo que el rol **no** puede hacer.",
                "**`taxi_city_mensual`:** data interval → mes, sensor en *reschedule*, reintentos, *timeout*, alerta y asset de salida, con `catchup=False` y `max_active_runs=1`.",
                "**Idempotencia demostrada desde Airflow** (`docs/idempotencia.md`): misma ejecución dos veces, `LastModified` idéntica.",
                "**Fallos provocados** (`docs/fallos.md`): reintento que se arregla solo, sensor agotado y fallo definitivo, con su línea en `alertas.log`.",
                "**Backfill de tres meses** sin duplicar y repetido con *All runs* sin cambios en S3 (`docs/backfill.md`).",
                "**Assets:** `taxi_city_verificar` corre sola cuando el productor actualiza `RAW_TLC`.",
                "**Dynamic task mapping:** `taxi_city_recarga` con una tarea por mes y validación previa.",
                "**README + ADR del disparo + runbook + historial de commits** útiles.",
                "**Teardown verificado** (todo lo de abajo).",
            ],
            "teardown": [
                {"t": "Guarda tus evidencias **en el repositorio** (`docs/`): capturas del Grid y de Assets, `alertas.log` y la salida de tus comprobaciones. Después de borrar no podrás recuperarlas. Haz `git commit` y `git push`."},
                {"t": "Detén Airflow: en la terminal donde corre `airflow standalone` pulsa **Ctrl+C**. Comprueba que no quedó nada de lo que iniciaste; si aparece alguno, detén **solo ese número** (PID).", "lang": "bash", "donde": "local", "titulo": "Verificar que Airflow se detuvo", "code": "pgrep -af airflow          # no debe listar nada\n# Si lista algo que TÚ iniciaste, detenlo por su número (la primera columna):\n# kill <PID>"},
                {"t": "Borra el entorno y la carpeta de metadatos de Airflow (base de datos, logs y contraseña generada).", "lang": "bash", "donde": "local", "titulo": "Local: Airflow", "code": "cd ~/de-lab/misiones/p03\nrm -rf airflow_home .venv .fallar_una_vez dags/__pycache__\nls -a | head -20"},
                {"t": "S3: vacía y elimina el bucket (con el perfil `admin`).", "lang": "bash", "donde": "local", "titulo": "S3", "code": "cd ~/de-lab/misiones/p03\nset -a; source .env; set +a; export AWS_PROFILE=admin     # recarga DELAB_BUCKET y cambia al perfil admin\naws s3 rm s3://$DELAB_BUCKET --recursive --dryrun         # mira qué borraría\naws s3 rb s3://$DELAB_BUCKET --force"},
                {"t": "IAM (higiene, no cuesta): quita la política del rol y borra rol y política.", "lang": "bash", "donde": "local", "titulo": "IAM", "code": "ACCOUNT=$(aws sts get-caller-identity --query Account --output text --profile admin)\naws iam detach-role-policy --role-name delab-p03-ingest-role --policy-arn \"arn:aws:iam::${ACCOUNT}:policy/delab-p03-ingest-policy\" --profile admin\naws iam delete-role --role-name delab-p03-ingest-role --profile admin\naws iam delete-policy --policy-arn \"arn:aws:iam::${ACCOUNT}:policy/delab-p03-ingest-policy\" --profile admin"},
                {"t": "Quita el bloque `[profile delab-p03]` de `~/.aws/config` (con VS Code) y borra tu `.env` de la misión.", "lang": "bash", "donde": "local", "titulo": "Limpiar variables y .env", "code": "rm -f ~/de-lab/misiones/p03/.env\nunset DELAB_BUCKET AWS_PROFILE ALERTA_WEBHOOK_URL"},
                {"t": "**Consola de AWS** → S3 e IAM → Roles: comprueba que ya no aparecen el bucket `delab-p03-…` ni el rol `delab-p03-ingest-role`."},
                {"t": "**Mañana**, revisa *Billing → Bills* o *Cost Explorer*: no debe aparecer ningún cargo nuevo de S3. Anota el costo total de la misión en tu README."},
            ],
            "retro": [
                "¿Qué parte de tu DAG era orquestación y cuál procesamiento? ¿Dónde estuvo la frontera más difícil de trazar?",
                "¿Qué te sorprendió al ver fallar y reintentar tareas en la interfaz?",
                "¿Qué concepto sientes que aún no podrías explicar sin mirar tus notas (data interval, asset, mapping)?",
            ],
            "pitch": {
                "guia": "En 30 segundos explica **cómo tu pipeline puede reintentar o repetir un mes sin duplicar nada**.",
                "ejemplo": "Cada ejecución sabe su mes por el data interval y llama a mi ingest.py, que compara una huella de la fuente con la guardada en S3 y omite lo que no cambió. Por eso un reintento o un backfill vuelven a correr la misma tarea y el bucket queda igual...",
            },
            "practica": [
                {"en": "What is the difference between orchestration and processing? What did Airflow do and what did your ingestion script do?", "es": "¿Cuál es la diferencia entre orquestación y procesamiento? ¿Qué hizo Airflow y qué hizo tu script de ingesta?"},
                {"en": "What is a data interval, and which month should the run that fires on February 1st ingest?", "es": "¿Qué es un data interval y qué mes debería ingerir la ejecución que corre el 1 de febrero?"},
                {"en": "Why do retries and backfills require idempotent tasks?", "es": "¿Por qué los reintentos y los backfills exigen tareas idempotentes?"},
                {"en": "When would you trigger a DAG by an asset instead of by a schedule?", "es": "¿Cuándo dispararías un DAG por un asset en vez de por un calendario?"},
                {"en": "How do you alert on pipeline failures without paging people for every transient retry?", "es": "¿Cómo alertas de fallos del pipeline sin avisar a nadie por cada reintento pasajero?"},
            ],
            "reunion": """En el **oral de cierre (20 min)** vas a:

1. **Mostrar** (3 min): tu Airflow corriendo, un backfill o una recarga en el Grid, `alertas.log` y el bucket vacío después del teardown.
2. **Responder** (≈ 12 min): preguntas abiertas sobre tu DAG, tus reintentos, tu idempotencia y tu decisión de cómo disparar.
3. **Transferir** (≈ 5 min): tu evaluador cambiará una condición (la fuente publica tarde, cuatrocientos meses por recargar, otro equipo quiere consumir el dato) y te pedirá que rediseñes en voz alta.

**Trae abiertos:** el Grid de tu DAG, tu ficha de decisión, tu ADR y `docs/fallos.md`. **No traigas** respuestas memorizadas: trae lo que observaste.""",
        },
    },

    # =========================================================================================
    "evaluador": {
        "resumen": """Misión de orquestación: el estudiante toma la ingesta idempotente de la M01 y la **opera** con Airflow 3: calendario con data interval, sensor, reintentos, alerta, backfill, assets y mapping. **Prioriza** (1) que entienda que Airflow **orquesta** y su script **procesa**, (2) que el data interval se traduce en un mes correcto y (3) que **demuestre** idempotencia con evidencia.

No exijas un DAG perfecto: exige que sepa **por qué** cada pieza está ahí. Antes de la reunión revisa (≈ 20 min): repositorio, `docs/` (idempotencia, fallos, backfill, assets, mapping), ADR y runbook. La ficha de decisión la verás en su pantalla.

**Esta misión se escribió sin ejecutarla.** Si el estudiante encuentra un nombre de parámetro, un menú o un comando distinto en su versión de Airflow, **no lo penalices**: pídele que muestre cómo lo resolvió con la documentación oficial.""",
        "conceptos_nucleo": [
            {"k": "Orchestration", "nombre": "Orquestación frente a procesamiento", "insignia": "🎼 Orquestador"},
            {"k": "Idempotency", "nombre": "Idempotencia bajo reintentos y backfills", "insignia": "🔁 Idempotente"},
            {"k": "Data interval", "nombre": "Data interval y ejecuciones reproducibles", "insignia": "🗓️ Intervalo de datos"},
            {"k": "Backfill", "nombre": "Backfills seguros", "insignia": "⏪ Backfill seguro"},
            {"k": "Asset", "nombre": "Programación por datos (assets)", "insignia": "📦 Por dato"},
        ],
        "checklist": [
            {"id": "c1", "item": "Airflow 3 local, reproducible y sin secretos en Git", "verificar": "README con los comandos exactos; `activar.sh`; entorno con constraints. En `git status`/`git ls-files`: sin `airflow_home/`, `.env`, `.venv/`.", "rojas": "`airflow_home/` en el repositorio (contiene una contraseña generada); instalación sin constraints; no sabe arrancar de cero.", "pts": 3},
            {"id": "c2", "item": "DAG mensual correcto: data interval → mes, calendario y parámetros", "verificar": "Lee `taxi_city_mensual.py`: `CronDataIntervalTimetable` (o equivalente con data interval), `start_date`/`end_date`, `catchup=False`, `max_active_runs=1`. Pídele explicar qué mes ingiere la ejecución del 1 de febrero (**enero**).", "rojas": "Ingiere el mes de la fecha de hoy; confunde la fecha de ejecución con el data interval; `catchup=True` sin saber qué provoca; sin `end_date` y sin explicar por qué.", "pts": 7},
            {"id": "c3", "item": "**Idempotencia demostrada** desde Airflow", "verificar": "`docs/idempotencia.md`: salida de `head-object` antes y después con **la misma** `LastModified`; log con «omito». Pídele repetir una ejecución en vivo.", "rojas": "Afirma idempotencia sin evidencia; reimplementó la ingesta dentro del DAG sin huella; no sabe cuál pieza hace idempotente al pipeline.", "pts": 8},
            {"id": "c4", "item": "Reintentos, *timeout*, sensor y **alerta** funcionando", "verificar": "`docs/fallos.md` con las tres pruebas; `alertas.log` con la línea del fallo definitivo (y **sin** línea del fallo que se arregló solo). Pide ver el intento 1 y el 2 en los logs.", "rojas": "Alerta en cada reintento; `except: pass` que oculta errores; sensor en modo *poke* sin saber el costo; sin `execution_timeout`.", "pts": 7},
            {"id": "c5", "item": "**Backfill** de tres meses sin duplicar", "verificar": "`docs/backfill.md`: 5 objetos en S3 y `LastModified` de enero intacta; segundo backfill (*All runs*) sin cambios.", "rojas": "No distingue backfill de catchup; backfill que cambia objetos ya subidos; no verificó S3.", "pts": 7},
            {"id": "c6", "item": "**Assets**: productor y consumidor", "verificar": "En la web: página del asset con productor (`ingerir`) y consumidor (`verificar`). El consumidor corrió sin disparo manual.", "rojas": "Un `ExternalTaskSensor`/disparo manual disfrazado; no sabe por qué el consumidor corrió aunque la ingesta no cambió nada.", "pts": 5},
            {"id": "c7", "item": "**Dynamic task mapping** con concurrencia controlada", "verificar": "`taxi_city_recarga`: instancias mapeadas visibles; validación antes de mapear; `max_active_tis_per_dag`. Pídele explicar `2024-13`.", "rojas": "Lista fija escrita a mano; mapea sin validar; no sabe por qué limitó la concurrencia.", "pts": 4},
            {"id": "c8", "item": "Decisión medida, ADR y runbook", "verificar": "Ficha con observaciones propias (qué pasó al disparar de las tres formas). El ADR cita esas observaciones. El runbook lo podría seguir alguien que no escribió el DAG.", "rojas": "«Assets es lo moderno» sin evidencia; runbook vacío; ficha copiada de la guía.", "pts": 4},
            {"id": "c9", "item": "Seguridad: rol de mínimo privilegio y secretos", "verificar": "Política solo sobre `raw/*`; prueba negativa (`aws s3 ls --profile delab-p03` falla); `.env` y `airflow_home/` ignorados; sin llaves.", "rojas": "Airflow corriendo con el perfil `admin`; `s3:*`; contraseña o `.env` en Git.", "pts": 3},
            {"id": "c10", "item": "**Teardown** verificado", "verificar": "Sin procesos de Airflow (`pgrep -af airflow`), sin `airflow_home/` ni `.venv/`, bucket y rol borrados. Si la reunión es el mismo día, que prometa revisar la factura a las 24 h.", "rojas": "Airflow aún corriendo; bucket o rol vivos; nunca revisó costos.", "pts": 2},
        ],
        "preguntas": [
            {"id": "P3-01", "proyectos": [3], "tipo": "concepto",
             "es": "¿Qué hace Airflow en tu pipeline y qué hace tu `ingest.py`? Si mañana cambias de orquestador, ¿qué conservas?",
             "en": "What does Airflow do in your pipeline and what does your ingest.py do? If you change orchestrators tomorrow, what do you keep?",
             "intencion": "Evalúa la distinción **orquestación vs procesamiento** y el diseño de tareas desacopladas del orquestador.",
             "anclas": {1: "“Airflow descarga los datos.”", 2: "Sabe que el script descarga y Airflow lo llama, pero no puede explicar qué se pierde o se gana al separarlos.", 3: "Airflow decide cuándo, en qué orden, cuántas veces y qué hacer si falla; `ingest.py` hace el trabajo y es reutilizable y probable sin Airflow; cambiar de orquestador conserva el script.", 4: "Además razona sobre aislamiento de dependencias (otro entorno), probar el script solo, observabilidad (qué log vive dónde) y cuándo sí conviene meter lógica dentro del DAG."},
             "errores": ["Meter la descarga y la lógica en el cuerpo del DAG", "Creer que Airflow procesa datos grandes", "No poder ejecutar el script sin Airflow"],
             "repreguntas": ["¿Cómo probarías `ingest.py` sin Airflow?", "¿Qué pasaría si usaran un operador de Python en vez de un subproceso?", "¿Dónde viven los logs de la descarga?"]},
            {"id": "P3-02", "proyectos": [3], "tipo": "concepto",
             "es": "La ejecución que corre el 1 de febrero, ¿qué mes de datos ingiere y por qué? ¿Qué cambia si la lanzas a mano?",
             "en": "The run that fires on February 1st: which month of data does it ingest and why? What changes if you trigger it manually?",
             "intencion": "Evalúa **data interval** frente a la fecha en que realmente corre una ejecución.",
             "anclas": {1: "“Febrero, porque corre en febrero.”", 2: "Sabe que es enero pero no puede explicar el concepto de data interval.", 3: "Explica que el intervalo va del 1 de enero al 1 de febrero y la ejecución corre cuando termina; usa `data_interval_start`; en un disparo manual no hay intervalo, por eso existe el parámetro `month`.", 4: "Además distingue fecha lógica, fecha de inicio real y de datos; cita las diferencias entre timetables con y sin data interval en Airflow 3 y qué rompe usar `now()`."},
             "errores": ["Usar la fecha de hoy en vez del data interval", "Confundir la fecha en que corre con el periodo que representa"],
             "repreguntas": ["¿Y si cambias el cron a semanal?", "¿Qué día corre el backfill de enero si lo pides en mayo?", "¿Por qué no usar `datetime.now()`?"]},
            {"id": "P3-03", "proyectos": [3], "tipo": "escenario",
             "es": "Un reintento ocurre justo después de que `ingest.py` subió el archivo pero antes de que Airflow marque la tarea como exitosa. ¿Qué pasa y por qué (no) es un problema?",
             "en": "A retry happens right after ingest.py uploaded the file but before Airflow marks the task as successful. What happens and why is it (not) a problem?",
             "intencion": "Evalúa **idempotencia ante reintentos** y la semántica *at-least-once* del orquestador.",
             "anclas": {1: "“Se sube dos veces.”", 2: "Sabe que la ingesta omite lo ya subido pero no lo relaciona con el reintento.", 3: "El reintento vuelve a ejecutar la tarea: ingest.py compara la huella, la encuentra igual y omite; el orquestador garantiza *al menos una* ejecución, así que la tarea debe tolerar repetirse.", 4: "Además distingue fallos que dejan estados parciales (subida a medias, metadatos), propone claves determinísticas y menciona transacciones, *exactly-once* aparente y qué haría con una tarea que no es idempotente."},
             "errores": ["Creer que Airflow garantiza ejecutar *exactamente una vez*", "Pensar que un fallo siempre significa «no hizo nada»"],
             "repreguntas": ["¿Y si fuera un INSERT en una tabla?", "¿Qué pasa si dos reintentos se solapan?"]},
            {"id": "P3-04", "proyectos": [3], "tipo": "depuracion",
             "es": "Son las 3 a.m. y llega una alerta de `taxi_city_mensual`. ¿Qué haces, en orden, y cómo decides si es seguro repetir?",
             "en": "It's 3 a.m. and you get an alert from taxi_city_mensual. What do you do, in order, and how do you decide whether it is safe to rerun?",
             "intencion": "Evalúa **operación**: lectura de logs, estados de tarea, runbook y criterio de repetición segura.",
             "anclas": {1: "“Lo vuelvo a correr.”", 2: "Mira el log pero sin un orden; no sabe distinguir fallo de la fuente, de permisos o de código.", 3: "Lee la alerta (DAG, tarea, error), abre el log del intento, clasifica la causa (fuente que no llegó, sesión de AWS caducada, bug), usa su runbook y solo repite si la tarea es idempotente.", 4: "Además distingue fallos transitorios de permanentes, decide si limpiar o no estados parciales, anota un postmortem breve y propone una mejora que evite repetir el incidente."},
             "errores": ["Repetir sin leer el error", "No saber dónde está el log del intento fallido", "Silenciar la alerta"],
             "repreguntas": ["¿Y si la causa es que tu sesión de AWS caducó?", "¿Qué le cuentas al consumidor del dato?"]},
            {"id": "P3-05", "proyectos": [3], "tipo": "tradeoff",
             "es": "Calendario, asset o disparo manual: ¿cuándo usarías cada uno? Apóyate en lo que observaste, no en definiciones.",
             "en": "Schedule, asset or manual trigger: when would you use each? Use what you observed, not definitions.",
             "intencion": "Evalúa el **criterio de diseño** para disparar pipelines con evidencia propia.",
             "anclas": {1: "“Assets es lo más moderno.”", 2: "Define los tres pero sin ejemplos propios ni contras.", 3: "Calendario para fuentes que publican a hora fija (con sensor si puede llegar tarde); asset cuando un productor propio actualiza un dato que otro DAG consume; manual para correcciones y recargas. Cita al menos una observación de su ficha.", 4: "Además combina (calendario como respaldo + asset), razona el costo de esperar, qué pasa con eventos que no cambian el dato y cómo lo explicaría a un equipo que no usa Airflow."},
             "errores": ["Elegir por moda", "Ignorar que el asset se actualiza aunque nada haya cambiado"],
             "repreguntas": ["¿Y si el productor no vive en Airflow?", "¿Cómo evitas que el consumidor corra sin necesidad?"]},
            {"id": "P3-06", "proyectos": [3], "tipo": "escenario",
             "es": "La TLC suele publicar el archivo con días de retraso. ¿Cómo esperas sin ocupar recursos y cuándo te rindes?",
             "en": "TLC often publishes the file days late. How do you wait without occupying resources, and when do you give up?",
             "intencion": "Evalúa **sensores**: modos *poke*/*reschedule*/*deferrable*, timeout y costo de esperar.",
             "anclas": {1: "“Con un `sleep`.”", 2: "Conoce los sensores pero no los modos ni el costo de un hueco ocupado.", 3: "Sensor en modo *reschedule* (o *deferrable*) con intervalo y *timeout* razonables; explica que *poke* ocupa un hueco; decide qué pasa al agotarse el tiempo (fallar y alertar).", 4: "Además calcula la espera total, propone un calendario con margen o un asset si la fuente avisa, y distingue «aún no existe» de «error de red»."},
             "errores": ["Un `time.sleep` largo dentro de una tarea", "Sensor sin timeout", "Tratar cualquier error de red como «aún no existe»"],
             "repreguntas": ["¿Cuántas consultas hizo tu sensor en 2 minutos?", "¿Qué pasa si el archivo llega a los 3 minutos?"]},
            {"id": "P3-07", "proyectos": [3], "tipo": "concepto",
             "es": "¿Qué diferencia hay entre catchup y backfill? ¿Cuándo usarías cada uno y qué riesgo tiene cada uno?",
             "en": "What is the difference between catchup and backfill? When would you use each and what is the risk of each?",
             "intencion": "Evalúa **catchup** y **backfill** y su relación con idempotencia y límites de carga.",
             "anclas": {1: "“Son lo mismo.”", 2: "Sabe que ambos recuperan el pasado pero no quién los inicia ni el riesgo.", 3: "Catchup: Airflow lanza solo todas las ejecuciones pendientes al activar el DAG (puede ser una avalancha); backfill: lo pide una persona para un rango. Ambos exigen tareas idempotentes y parametrizadas por data interval.", 4: "Además propone límites (`max_active_runs`, ventanas, concurrencia), cómo evitar presionar la fuente o la factura y cómo verificar el resultado (conteos, huellas)."},
             "errores": ["Activar `catchup=True` en un DAG con años de historia sin límites", "Usar la fecha de hoy dentro de la tarea"],
             "repreguntas": ["¿Cuántas ejecuciones se crean si el DAG empieza hace 5 años y es diario?", "¿Cómo compruebas que un backfill no duplicó?"]},
            {"id": "P3-08", "proyectos": [3], "tipo": "escenario",
             "es": "Alguien lanza dos backfills solapados mientras corre el calendario. ¿Qué te protege y qué no?",
             "en": "Someone launches two overlapping backfills while the schedule runs. What protects you and what doesn't?",
             "intencion": "Evalúa **concurrencia** en el orquestador: `max_active_runs`, límites por tarea y diseño idempotente.",
             "anclas": {1: "“Airflow lo maneja.”", 2: "Menciona límites pero no cuáles ni dónde se configuran.", 3: "`max_active_runs=1` serializa las ejecuciones del DAG; `max_active_tis_per_dag` limita una tarea; pero lo que de verdad protege es que cada ejecución sea idempotente y por mes.", 4: "Además habla de pools, de bloqueos o claves únicas en el destino y de qué cambia en un ejecutor distribuido con una base de metadatos real."},
             "errores": ["Creer que la concurrencia en Airflow elimina la necesidad de idempotencia"],
             "repreguntas": ["¿Qué pasa si dos ejecuciones suben el mismo objeto a la vez?", "¿Dónde pondrías un pool?"]},
            {"id": "P3-09", "proyectos": [3], "tipo": "diseno",
             "es": "Diseña la alerta de este pipeline: ¿quién se entera, por qué canal y cómo evitas el ruido de los reintentos pasajeros?",
             "en": "Design this pipeline's alerting: who gets notified, through which channel, and how do you avoid noise from transient retries?",
             "intencion": "Evalúa **alertas útiles**: momento (fallo definitivo vs reintento), canal, contenido y fatiga de alertas.",
             "anclas": {1: "“Un correo siempre que algo falle.”", 2: "Distingue fallo de reintento pero no define contenido ni destinatario.", 3: "Alerta solo cuando se agotan los reintentos; incluye DAG, tarea, run, error y enlace al log; canal acorde (chat/guardia); runbook enlazado.", 4: "Además define severidades, SLAs de frescura, agrupa alertas, mide el ruido y propone alertar por **dato que no llegó** además de por tarea que falló."},
             "errores": ["Alertar en cada intento", "Alertas sin contexto accionable"],
             "repreguntas": ["¿Cómo sabrías que una tarea **no corrió**?", "¿Qué verías si la alerta misma falla?"]},
            {"id": "P3-10", "proyectos": [3], "tipo": "concepto",
             "es": "¿Qué viaja por XCom en tu DAG y qué nunca debería viajar por ahí?",
             "en": "What travels through XCom in your DAG and what should never travel through it?",
             "intencion": "Evalúa el uso correcto de **XCom** y el paso de datos entre tareas.",
             "anclas": {1: "“Todo lo que devuelve una función.”", 2: "Sabe que son mensajes pero no el límite de tamaño ni su almacenamiento.", 3: "Valores pequeños (el mes, contadores, rutas) guardados en la base de metadatos; los datos grandes van a S3 y por XCom solo su ubicación.", 4: "Además menciona serialización, backends personalizados, el costo en la base de metadatos y por qué un DataFrame por XCom es un error."},
             "errores": ["Pasar un dataset completo por XCom"],
             "repreguntas": ["¿Dónde se guarda un XCom?", "¿Qué pasa si devuelves 200 MB desde una tarea?"]},
            {"id": "P3-11", "proyectos": [3], "tipo": "conducta",
             "es": "Tu Airflow corre en tu computador. ¿Qué pasa si lo apagas, si caduca tu sesión de AWS o si subes la carpeta a GitHub sin cuidado?",
             "en": "Your Airflow runs on your laptop. What happens if you shut it down, if your AWS session expires, or if you push the folder to GitHub carelessly?",
             "intencion": "Evalúa **operación segura y realista**: disponibilidad, credenciales temporales y secretos en el repositorio.",
             "anclas": {1: "“No lo había pensado.”", 2: "Sabe que se detiene pero no relaciona la caducidad de SSO ni la contraseña generada.", 3: "Sin su máquina no hay ejecuciones; las credenciales SSO caducan y una tarea larga falla con *token expired*; `airflow_home/` contiene una contraseña y no debe subirse; explica cómo lo evitó.", 4: "Además propone el equivalente de producción (despliegue gestionado, rol de ejecución en vez de SSO, gestor de secretos, base de metadatos PostgreSQL, alta disponibilidad)."},
             "errores": ["Subir `airflow_home/` o `.env`", "Asumir que SSO dura indefinidamente"],
             "repreguntas": ["¿Cómo darías a Airflow credenciales sin llaves en producción?", "¿Qué pasaría si dos personas usan tu `.env`?"]},
            {"id": "P3-12", "proyectos": [3], "tipo": "escenario",
             "es": "Ahora son 400 meses por recargar y 30 DAGs parecidos. ¿Qué cambias de lo que construiste y cuándo dejarías de usar Airflow?",
             "en": "Now there are 400 months to reload and 30 similar DAGs. What do you change and when would you stop using Airflow?",
             "intencion": "Evalúa razonamiento de **escala y límites** del orquestador sin sobre-ingeniería.",
             "anclas": {1: "“Una máquina más grande.”", 2: "Habla de ejecutores pero sin base de metadatos, concurrencia ni costo.", 3: "Mapping con límites y lotes, un ejecutor adecuado, PostgreSQL como base de metadatos, pools, DAGs generados a partir de una configuración y conciencia de que Airflow orquesta, no procesa.", 4: "Además razona cuándo basta un cron o un servicio gestionado, la complejidad operativa de Airflow, el costo de su infraestructura y cómo medir antes de migrar."},
             "errores": ["Mapear 400 tareas sin límite de concurrencia", "Copiar y pegar 30 DAGs"],
             "repreguntas": ["¿Qué límite tiene SQLite aquí?", "¿Qué señales te harían salir de Airflow?"]},
            {"id": "P3-13", "proyectos": [3], "tipo": "tradeoff",
             "es": "Llamaste a `ingest.py` como un subproceso con otro entorno de Python. ¿Qué ventajas y qué riesgos tiene frente a importar la función en el DAG?",
             "en": "You called ingest.py as a subprocess with a different Python environment. What are the pros and cons compared with importing the function in the DAG?",
             "intencion": "Evalúa el **trade-off de aislamiento** de dependencias frente a simplicidad y observabilidad.",
             "anclas": {1: "“Es lo que dice la guía.”", 2: "Menciona que usa otro entorno pero no sus consecuencias.", 3: "Aísla dependencias y versiones (Airflow no necesita boto3 ni pyarrow), permite probar el script solo; contras: arranque más lento, logs en dos capas, hay que pasar variables de entorno y manejar el código de salida.", 4: "Además cita alternativas (entorno externo, operadores de entorno virtual, contenedores o pods, paquetes instalables) y decide según equipo y escala."},
             "errores": ["No manejar el código de salida", "Heredar el entorno equivocado (`VIRTUAL_ENV`)"],
             "repreguntas": ["¿Qué pasaría con el log si el subproceso imprime mucho?", "¿Qué hace `VIRTUAL_ENV` y por qué lo quitaste?"]},
        ],
        "cartas": [
            {"titulo": "Cambia el cron", "giro": "Negocio pide que el pipeline corra cada semana en vez de cada mes.", "pregunta": "¿Qué parte de tu DAG deja de ser correcta y por qué?", "buscar": "El mapeo «data interval → mes» (ya no hay un mes por ejecución), la idempotencia por clave de archivo, qué significa ahora el backfill."},
            {"titulo": "La fuente publica tarde", "giro": "La TLC publica enero a mediados de marzo.", "pregunta": "¿Qué ocurre con tus ejecuciones del 1 de febrero y del 1 de marzo? ¿Qué cambias?", "buscar": "Sensor con timeout largo o *deferrable*, margen en el calendario, asset externo, alerta por frescura; no reintentar a ciegas."},
            {"titulo": "La sesión caducó", "giro": "A las 3 a.m. caduca la sesión SSO con la que corre tu Airflow.", "pregunta": "¿Qué ves por la mañana y cómo lo evitarías en producción?", "buscar": "Errores de *token expired*, reintentos inútiles, un rol de ejecución sin SSO, gestor de secretos, alerta que explique la causa."},
            {"titulo": "Doble backfill", "giro": "Dos compañeros lanzan el mismo backfill al mismo tiempo.", "pregunta": "¿Qué protege tus datos y qué protege tu factura?", "buscar": "Idempotencia como defensa real, `max_active_runs`, límites por tarea, claves determinísticas, verificación posterior."},
            {"titulo": "400 meses", "giro": "Hay que recargar 400 archivos y el backfill tarda días.", "pregunta": "¿Qué cambias en el mapping, la concurrencia y el costo?", "buscar": "Lotes, límites, pools, base de metadatos real, reintentos por archivo, reproducibilidad y cuánto cuesta cada ejecución."},
            {"titulo": "El consumidor corrió sin cambios", "giro": "`taxi_city_verificar` corre cada vez, aunque la ingesta omitió todo.", "pregunta": "¿Es un bug? ¿Cómo lo mejorarías?", "buscar": "El asset se registra cuando la tarea termina bien; solo emitir cuando hubo cambio (condicional), metadatos en el evento, o filtrar en el consumidor."},
        ],
        "clave": [
            {"titulo": "Cifras reutilizadas de la Misión 01 (las de esta misión no se ejecutaron)", "md": """- **Tamaños en S3:** enero 49 961 641 B · febrero 50 349 284 B · marzo 60 078 280 B · zonas 12 331 B · clima ≈ 62 KB.
- **Objetos en `raw/`:** tras la primera ejecución (enero): **3** (viaje de enero, zonas y clima). Tras febrero y marzo: **5**. Total ≈ **160 MB**.
- **Mes que ingiere cada ejecución programada:** 1-feb → 2024-01 · 1-mar → 2024-02 · 1-abr → 2024-03.
- **Backfill 2024-01-01 → 2024-03-31:** **3** ejecuciones (una por mes); con `max_active_runs=1` corren de una en una.
- **Mapping por defecto** (`2024-01,2024-02,2024-03`): **3** instancias de `ingerir_mes`. Con `2024-13` falla `listar_meses` y **0** instancias. Con `2024-01,2024-01,2024-02`: **2** (el `set` quita el duplicado)."""},
            {"titulo": "Qué debe ver el estudiante en cada paso", "md": """- **Hola Airflow:** tres cuadros verdes; XCom de `contar` = 3. Si rompe `contar`, `saludar` queda como *upstream failed*.
- **Primera ejecución real:** `esperar_fuente` → `ingerir`; XCom aproximado `{"mes": "2024-01", "subidos": 3, "omitidos": 0}` (los contadores dependen de los mensajes de su `ingest.py`).
- **Repetir enero:** XCom `{"subidos": 0, "omitidos": 3}`; `LastModified` idéntica; **3** objetos.
- **Prueba A:** intento 1 falla («Fallo de prueba a propósito»), intento 2 pasa tras ≈ 20 s; **sin** línea en `alertas.log`.
- **Prueba B (`2099-01`):** el sensor consulta cada 30 s durante ≈ 120 s, falla por *timeout* (sin reintentos); `ingerir` = *upstream failed*; **1** línea en `alertas.log` con tarea `esperar_fuente`.
- **Prueba C (perfil inexistente):** `ingerir` hace **3** intentos (1 + 2 reintentos) separados ≈ 20 s; **1** línea en `alertas.log` con tarea `ingerir`.
- **Assets:** la página del asset `taxi_city_raw_tlc` muestra productor y consumidor; el resumen de `verificar` trae `archivos: 3` y `problemas: []`. Varias señales seguidas pueden fundirse en **una** ejecución del consumidor."""},
            {"titulo": "Comportamiento esperado de Airflow 3 (escrito desde la documentación, NO verificado)", "md": """Si algo difiere en la versión del estudiante, valora que lo resuelva con la documentación oficial.

- Imports: `from airflow.sdk import Asset, Param, dag, task`; el calendario con data interval usa `airflow.timetables.interval.CronDataIntervalTimetable`.
- En Airflow 3 `catchup` es `False` por defecto, un `schedule` de texto cron usa por defecto un *trigger timetable* (sin data interval clásico) y `logical_date` puede ser nula en disparos manuales: por eso el DAG usa `CronDataIntervalTimetable`.
- `@task.sensor(mode="reschedule", poke_interval, timeout)` con retorno booleano. Un *timeout* del sensor falla **sin** reintentos.
- `on_failure_callback` por tarea: se llama solo al agotar reintentos (para los reintentos existe `on_retry_callback`).
- `end_date` del DAG impide que el calendario cree ejecuciones posteriores; los backfills y los disparos manuales deberían seguir funcionando (**no verificado**: si en la versión del estudiante `end_date` bloquea los disparos manuales, la guía le indica quitarlo). Un disparo manual en un DAG **pausado** puede quedarse en *queued*.
- Backfill por la interfaz (*Trigger → Backfill*) o por `airflow backfill create` (reemplaza al antiguo `airflow dags backfill`).
- Un asset registra un evento cuando la tarea con `outlets` termina bien, **aunque** `ingest.py` haya omitido todo.
- `airflow standalone` usa un gestor de autenticación simple: usuario `admin`, contraseña generada impresa en la terminal y guardada en `airflow_home/`.
- Los archivos de DAG nuevos se detectan en el intervalo `refresh_interval` (por defecto 5 min; `activar.sh` lo baja a 15 s)."""},
            {"titulo": "Trampas conocidas de esta misión", "md": """- **`airflow_home/` en Git:** contiene una contraseña generada y la base de datos. El `.gitignore` debe tenerlo **antes** del primer commit.
- **Terminales sin `activar.sh`:** `airflow dags list` usa otra base (`~/airflow`) y «no ve» nada.
- **`VIRTUAL_ENV` heredado:** si no se quita, `uv run` avisa y puede usar el entorno equivocado (Airflow en lugar de la M01).
- **Interruptor de pausa:** DAGs en pausa dejan los disparos en *queued*.
- **Callback con paréntesis** (`alerta_fallo()`): se ejecuta al parsear. **Callbacks en cada reintento:** ruido.
- **Poke en vez de reschedule:** el sensor ocupa un hueco mientras espera.
- **Usar `datetime.now()`** en lugar del data interval: un backfill de enero hecho en mayo ingeriría mayo.
- **`.env` de la M01** apuntando al bucket borrado: el DAG lee el `.env` de la **M03**.
- **Mapping paralelo:** subir zonas y clima a la vez (pisarse) y bloqueos de SQLite (*database is locked*).
- **IAM recién creado:** el rol puede tardar ≈ 20 s en poder asumirse.
- **WSL:** trabajar en `/mnt/c/...` (lento) y olvidar instalar `uv` y AWS CLI **dentro** de Ubuntu."""},
            {"titulo": "Magnitudes (orientativas, no medidas)", "md": """- Primer arranque de `airflow standalone`: ≈ 1–3 min. Un archivo de DAG nuevo aparece en ≈ 15–60 s.
- Ejecución de un mes ya ingerido (todo omitido): del orden de decenas de segundos (arranque de `uv` + tres `HEAD`). Con subida de un archivo de ≈ 50–60 MB: depende de la red, del orden de 1–3 min.
- Costo de AWS: centavos (S3 de ≈ 160 MB durante unas horas y solicitudes). Airflow local: 0 USD."""},
        ],
        "soluciones": [
            {"titulo": "Cómo llamar a la ingesta desde el DAG", "d": "- **Subproceso con `uv run --project`** (referencia): aísla dependencias; simple y portable.\n- **Importar la función** en el DAG: válido si instalas `boto3`/`requests` en el entorno de Airflow; menos aislamiento.\n- **`@task.external_python`/entorno virtual** apuntando al Python de la M01: válido y más idiomático en Airflow; exige la ruta del intérprete.\n- **`BashOperator`** con el comando: válido, pero devuelve texto en vez de un resultado estructurado.\n- No es válido: reimplementar la descarga dentro del DAG sin huella ni validación."},
            {"titulo": "Calendario", "d": "- **`CronDataIntervalTimetable(\"0 0 1 * *\")`** (referencia): data interval explícito.\n- **`schedule=\"@monthly\"`** o cron de texto: válido si el estudiante comprueba qué data interval recibe en su versión y lo explica.\n- Lo inválido: derivar el mes de `datetime.now()`."},
            {"titulo": "Alertas", "d": "- **Callback que escribe un log** (referencia) + webhook opcional.\n- **Correo** con SMTP: válido pero exige un servidor; no lo pidas.\n- **Callback por reintento**: aceptable solo si el estudiante explica el ruido y lo separa del fallo definitivo."},
            {"titulo": "Mapping", "d": "- `.expand(mes=listar_meses())` (referencia).\n- Un bucle `for` dentro de una sola tarea: válido pero pierde reintentos y visibilidad por mes.\n- `expand` sobre una lista fija escrita en el DAG: válido, pero no es *dynamic* en sentido práctico; pregunta por qué."},
        ],
        "referencia": [
            {"archivo": "dags/hola_taxi.py", "lang": "python", "code": HOLA},
            {"archivo": "dags/taxi_common.py", "lang": "python", "code": ref("taxi_common.py")},
            {"archivo": "dags/taxi_city_mensual.py", "lang": "python", "code": ref("taxi_city_mensual.py")},
            {"archivo": "dags/taxi_city_verificar.py", "lang": "python", "code": ref("taxi_city_verificar.py")},
            {"archivo": "dags/taxi_city_recarga.py", "lang": "python", "code": ref("taxi_city_recarga.py")},
            {"archivo": "verificar_raw.py", "lang": "python", "code": VERIFICAR_RAW},
            {"archivo": "activar.sh", "lang": "bash", "code": ACTIVAR},
            {"archivo": "policy.json", "lang": "json", "code": POLICY},
            {"archivo": "trust.json", "lang": "json", "code": TRUST},
        ],
        "pistas": [
            "Empieza con: «¿qué mes ingiere la ejecución del 1 de febrero y cómo lo sabe tu DAG?». Si responde «febrero», es la señal de que no entendió el data interval.",
            "Pide ver **en vivo** una ejecución repetida: el log con «omito» y `head-object` con la misma `LastModified`. Si no tiene evidencia, no la dejes pasar con la palabra «idempotente».",
            "Pídele abrir el log del **intento 1 y el intento 2** de la prueba A y el `alertas.log`: ¿por qué aparece solo la línea del fallo definitivo?",
            "Abre el DAG y busca `datetime.now()`, `catchup=True` sin explicación, un callback con paréntesis y un sensor sin `timeout` o en modo *poke*.",
            "En `git ls-files` busca `airflow_home/`, `.env` y `.venv/`. Si aparecen, hay una contraseña expuesta: es un punto rojo aunque el resto esté perfecto.",
            "Pregunta por qué el consumidor corrió aunque la ingesta no cambió nada: separa a quien entiende el evento de asset de quien solo siguió los pasos.",
            "Carta recomendada para cerrar: **Cambia el cron** (une data interval, idempotencia y backfill). Si va muy bien: **La sesión caducó**.",
            "No penalices diferencias de nombres, menús o parámetros respecto a la guía: esta misión se escribió sin ejecutarla. Pide que lo resuelva con la documentación oficial.",
        ],
    },
}
