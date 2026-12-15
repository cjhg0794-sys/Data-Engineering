# -*- coding: utf-8 -*-
"""Misión 01 · Taxi City (piloto completo)."""
from pathlib import Path

REF = Path(__file__).resolve().parent.parent / "referencia" / "p01"


def ref(rel):
    return (REF / rel).read_text(encoding="utf-8").rstrip("\n")


SQL_SELECT = ref("sql/04_curated_select.sql")
SKELETON = ref("ingest_skeleton.py")
PG_SKELETON = ref("pg_load_skeleton.py")   # opción C: esqueleto del cargador (la solución está en referencia/p01/pg_load.py)
PG_QUERY = ref("pg_query.py")              # opción C: ejecuta un .sql contra PostgreSQL y mide el tiempo
PG_PLAN = ref("sql/13_pg_plan.sql")        # opción C: EXPLAIN antes y después de un índice

# ---------------------------------------------------------------------------- pistas del ingest (3 niveles)
H_SESSION = r'''**Sobre `http_session`.** Piensa en un `requests.Session` al que le montas un `HTTPAdapter` con una política de reintentos.''', \
    r'''**`http_session`:** busca `urllib3.util.retry.Retry`. Parámetros que importan: `total`, `backoff_factor`, `status_forcelist` (429 y 5xx) y `allowed_methods` (solo métodos seguros de repetir: GET y HEAD).''', \
    r'''```python archivo
retry = Retry(total=5, backoff_factor=1.0, status_forcelist=(429, 500, 502, 503, 504),
              allowed_methods=frozenset({"GET", "HEAD"}), respect_retry_after_header=True)
s = requests.Session()
s.mount("https://", HTTPAdapter(max_retries=retry))
```'''

H_EXISTS = r'''**Sobre `already_ingested`.** `s3.head_object` pide solo los metadatos. Mira `e.response["Error"]["Code"]`: **404** significa “no existe”; **403** significa “no tengo permiso”. No son lo mismo.''', \
    r'''**`already_ingested`:** al subir, guarda la huella de la fuente en `Metadata={"source-fingerprint": ...}`. Aquí compárala con `head["Metadata"]["source-fingerprint"]`. S3 pone las claves de metadatos en minúsculas.''', \
    r'''```python archivo
try:
    head = s3.head_object(Bucket=bucket, Key=key)
except ClientError as e:
    if e.response["Error"]["Code"] in ("404", "NoSuchKey", "NotFound"):
        return False
    raise                       # 403, 5xx...: que se vea
return head.get("Metadata", {}).get("source-fingerprint") == fingerprint
```'''

H_DOWNLOAD = r'''**Sobre `download`.** Una descarga puede cortarse sin lanzar error. ¿Cómo sabes que el archivo está completo? Compara el tamaño final con lo que dijo la fuente (`Content-Length`).''', \
    r'''**`download`:** un bucle `for n in range(1, attempts + 1)` con `try/except (requests.RequestException, OSError)`. Entre intentos espera `2 ** n` segundos más un poco de azar (*jitter*) para que muchos clientes no reintenten a la vez.''', \
    r'''```python archivo
with http.get(url, stream=True, timeout=(10, 60)) as r:
    r.raise_for_status()
    with open(dest, "wb") as f:
        for chunk in r.iter_content(chunk_size=1024 * 1024):
            f.write(chunk)
if expected_size is not None and os.path.getsize(dest) != expected_size:
    raise OSError("tamaño distinto del esperado")
```'''

H_FP = r'''**Sobre `remote_fingerprint`.** Un `HEAD` devuelve cabeceras sin descargar el cuerpo. Busca `Content-Length`, `ETag` y `Last-Modified`.''', \
    r'''**`remote_fingerprint`:** la huella debe cambiar **si y solo si** la fuente republica el archivo. El `ETag` suele servir. La API del clima no devuelve ninguna cabecera útil: ahí decide qué huella estable usar y por qué.''', \
    r'''Orden de preferencia: `ETag` → `f"{size}-{last_modified}"` → `f"static:{url}"` (la URL con fechas fijas identifica un dato que no cambia).'''

MD_Q2_SKEL = r'''-- Q2 · ¿la lluvia cambia las propinas?
-- Reglas: viajes pagados con tarjeta (payment_type = 1) y fare_amount > 0.
-- "Llueve" = precip_mm > 0 en la hora de la subida.
WITH viajes AS (
  SELECT date_trunc('hour', ___) AS hour_ts, tip_amount, fare_amount
  FROM delab_p01.curated_trips_parquet
  WHERE payment_type = ___ AND fare_amount > 0
)
SELECT w.precip_mm > 0 AS llueve,
       count(*) AS viajes,
       round(100.0 * sum(___) / sum(___), 2) AS propina_pct
FROM viajes v
JOIN delab_p01.curated_weather w ON ___ = ___
GROUP BY 1
ORDER BY 1;'''

MD_Q1_SKEL = r'''-- Q1 · ¿cuánto ingreso genera cada borough por mes?
SELECT z.borough,
       t.pickup_month,
       round(sum(___), 2) AS ingresos
FROM delab_p01.curated_trips_parquet t
JOIN delab_p01.curated_zones z ON ___ = ___
GROUP BY 1, 2
ORDER BY 1, 2;'''

MD_Q3_SKEL = r'''-- Q3 · las 3 horas con más viajes de cada borough
WITH por_hora AS (
  SELECT z.borough, hour(t.pickup_ts) AS hora, count(*) AS viajes
  FROM delab_p01.curated_trips_parquet t
  JOIN delab_p01.curated_zones z ON t.pulocationid = z.locationid
  GROUP BY 1, 2
),
ranking AS (
  SELECT borough, hora, viajes,
         ___() OVER (PARTITION BY ___ ORDER BY ___ DESC) AS rk
  FROM por_hora
)
SELECT borough, hora, viajes, rk
FROM ranking
WHERE rk <= 3
ORDER BY borough, rk, hora;'''

# ---------------------------------------------------------------------------- pistas del cargador a PostgreSQL (opción C)
H_PG_CONN = r'''**TODO 1.** ¿Cómo evitar escribir la contraseña en el código? Las herramientas de PostgreSQL leen por sí solas variables de entorno con nombres fijos: `PGHOST`, `PGUSER`, `PGPASSWORD`, `PGDATABASE` y `PGSSLMODE`. Míralas en tu `.env`.''', \
    r'''`psycopg.connect()` **sin argumentos** usa esas variables. Úsalo dentro de un `with`: al salir del bloque **confirma** (*commit*) si todo fue bien y **revierte** (*rollback*) si hubo un error.''', \
    r'''```python archivo
with psycopg.connect() as conn, conn.cursor() as cur:
```'''

H_PG_IDEM = r'''**TODO 2.** Si corres el script dos veces, ¿cuántas filas tendrá enero? Antes de cargar hay que dejar ese mes **vacío**: borra lo que ya hubiera con ese `source_month`.''', \
    r'''Un `DELETE ... WHERE source_month = %s` y el valor como **parámetro** `(primer_dia,)`: psycopg lo inserta de forma segura (nunca armes el SQL con f-strings). Como todo ocurre en **una sola transacción**, si el `COPY` falla, el `DELETE` también se revierte.''', \
    r'''```python archivo
cur.execute("DELETE FROM raw_trips WHERE source_month = %s", (primer_dia,))
```'''

H_PG_ROWS = r'''**TODO 3.** `to_pydict()` te da **columnas** (`{"PULocationID": [237, 140, ...], ...}`), pero `COPY` quiere **filas**. ¿Cómo giras una lista de listas? Mira la función `zip`.''', \
    r'''`zip(*listas)` recorre varias listas a la vez y entrega una tupla por posición. Pásale las columnas **en el orden de `COLUMNAS`**. Cada fila que escribas empieza con `primer_dia` (la columna `source_month`).''', \
    r'''```python archivo
for fila in zip(*(columnas[c] for c in COLUMNAS)):
    copy.write_row((primer_dia, *fila))
```'''

PG_CURATED_SKEL = r'''-- Opción C · capa curated en PostgreSQL: las MISMAS reglas R1–R4 que en Athena.
-- source_month es el mes del archivo de origen (día 1), como la carpeta month=MM de S3.
DROP TABLE IF EXISTS curated_trips;

CREATE TABLE curated_trips AS
SELECT pickup_ts, dropoff_ts, pulocationid, payment_type,
       fare_amount, tip_amount, total_amount, trip_distance,
       to_char(pickup_ts, 'YYYY-MM') AS pickup_month
FROM raw_trips
WHERE pickup_ts >= source_month
  AND pickup_ts <  source_month + ___                  -- R1: la subida cae dentro del mes del archivo
  AND dropoff_ts ___ pickup_ts                         -- R2: la bajada no es anterior a la subida
  AND total_amount ___ 0                               -- R3
  AND trip_distance ___ 0;                             -- R4

ANALYZE curated_trips;                                 -- actualiza las estadísticas del planificador

SELECT pickup_month, count(*) AS filas FROM curated_trips GROUP BY 1 ORDER BY 1;'''

PG_QUERIES_SKEL = r'''-- Q1 · ingresos por borough y mes
SELECT z.borough, t.pickup_month, round(sum(t.total_amount), 2) AS ingresos
FROM curated_trips t
JOIN zones z ON t.pulocationid = z.locationid
GROUP BY 1, 2
ORDER BY 1, 2;

-- Q3 · las 3 horas con más viajes de cada borough
WITH por_hora AS (
  SELECT z.borough, ___ AS hora, count(*) AS viajes     -- la hora de t.pickup_ts, como entero
  FROM curated_trips t
  JOIN zones z ON t.pulocationid = z.locationid
  GROUP BY 1, 2
),
ranking AS (
  SELECT borough, hora, viajes,
         rank() OVER (PARTITION BY borough ORDER BY viajes DESC) AS rk
  FROM por_hora
)
SELECT borough, hora, viajes, rk
FROM ranking
WHERE rk <= 3
ORDER BY borough, rk, hora;'''

ADR = r'''# ADR-001 · Formato de la capa curated
- **Estado:** aceptada · **Fecha:** AAAA-MM-DD

## Contexto
(Qué problema, qué restricciones: costo, equipo, volumen, quién consume.)

## Opciones consideradas
- **A · Parquet particionado.** …
- **B · Iceberg en Athena.** …
- **C · PostgreSQL en Amazon RDS.** …

## Decisión
Elijo **X** porque …  (usa tus números: MB escaneados, tiempo, costo, pasos para reemplazar un mes)

## Consecuencias
- (+) …
- (−) …

## Cuándo la revisaría
Cambiaría a **Y** si …  (volumen, equipo, requisito de latencia, nuevo consumidor)'''

POLICY = ref("policy.json")

PROYECTO = {
    "id": "p01",
    "estudiante": {
        "meta": {
            "verificado": "2026-12-14",
            "versiones": [
                ["Datos TLC", "Yellow Taxi · enero, febrero y marzo de 2024 (Parquet, esquema idéntico los 3 meses)"],
                ["Python / uv", "3.11+ · `uv` 0.9+ · `requests`, `boto3`, `pyarrow`, `psycopg` (últimas estables)"],
                ["AWS CLI", "v2 con perfil SSO `admin`"],
                ["Athena", "Motor versión 3 (por defecto). Tablas Iceberg v2"],
                ["PostgreSQL en RDS (opción C)", "Versión por defecto de la consola · instancia `db.t4g.micro` con 20 GiB · ≈ 0,02–0,03 USD por hora encendida (precio de lista aproximado: confírmalo en la página de precios de RDS)"],
                ["Región AWS", "us-east-1 (N. Virginia)"],
                ["Precio de lista Athena", "≈ 5 USD por TB escaneado, mínimo 10 MB por consulta (confírmalo en la página de precios)"],
            ],
        },
        "ticket": {
            "de": "Ana Ruiz · Dirección de Movilidad, Taxi City",
            "texto": """Necesitamos entender **cuándo y dónde se mueven los taxis amarillos** y si la lluvia cambia las propinas. Tengo tres meses de viajes, un catálogo de zonas y el clima por hora.

No quiero una hoja de cálculo: quiero **un lago de datos pequeño pero serio**, que cueste centavos, que pueda reconstruirse mañana desde cero y que **tú puedas explicarme** con tus propias palabras.""",
        },
        "aprender": [
            "Ingesta [[Idempotency|idempotente]] con reintentos hacia [[S3]] (correrla dos veces no cambia nada)",
            "Capas **raw** y **curated**, y [[Partitioning|particionado]] con [[Partition pruning|poda de particiones]]",
            "[[Athena]] y el [[Glue Data Catalog]]: tablas externas, CTAS y SQL",
            "**Parquet vs Iceberg vs [[PostgreSQL]] en [[Amazon RDS]]**: medir y decidir (no opinar)",
            "[[IAM]] de **mínimo privilegio** con un rol y un perfil de la CLI",
        ],
        "practicar": [
            "Escribir y leer SQL en Athena y en PostgreSQL (más de 20 consultas)",
            "**Medir antes de decidir** (datos escaneados, tiempo, costo por consulta y por hora)",
            "Pensar en repetición: “¿y si lo corro dos veces?”",
            "Leer errores de permisos (`AccessDenied`), de tipos de datos y de conexión (red, contraseña)",
        ],
        "radar": ["S3", "IAM", "Least privilege", "Idempotency", "Parquet", "Partitioning", "Partition pruning", "Glue Data Catalog", "Athena", "Apache Iceberg", "Open table format", "Window function", "FinOps", "Data lake", "Amazon RDS", "PostgreSQL", "Security group"],
        "arquitectura": {
            "title": "Arquitectura de Taxi City",
            "nodes": [
                {"id": "tlc", "label": "TLC (CloudFront)", "sub": "viajes · Parquet", "kind": "src", "col": 0, "row": 0},
                {"id": "zon", "label": "Zonas CSV", "sub": "catálogo", "kind": "src", "col": 0, "row": 1},
                {"id": "wx", "label": "Open-Meteo API", "sub": "clima · JSON", "kind": "src", "col": 0, "row": 2},
                {"id": "py", "label": "ingest.py", "sub": "reintentos + idempotencia", "kind": "proc", "col": 1, "row": 1},
                {"id": "iam", "label": "Rol IAM", "sub": "mínimo privilegio", "kind": "sec", "col": 1, "row": 2},
                {"id": "raw", "label": "S3 · raw/", "sub": "tal como llega", "kind": "store", "col": 2, "row": 1},
                {"id": "pg", "label": "RDS PostgreSQL", "sub": "opción C · solo tu IP", "kind": "serve", "col": 2, "row": 2},
                {"id": "ath", "label": "Athena", "sub": "workgroup + límite", "kind": "proc", "col": 3, "row": 1},
                {"id": "glue", "label": "Glue Catalog", "sub": "tablas y particiones", "kind": "store", "col": 3, "row": 0},
                {"id": "bud", "label": "Budgets + teardown", "sub": "costo bajo control", "kind": "ops", "col": 3, "row": 2},
                {"id": "cur", "label": "S3 · curated/", "sub": "A Parquet · B Iceberg", "kind": "store", "col": 4, "row": 1},
            ],
            "edges": [["tlc", "py"], ["zon", "py"], ["wx", "py"], ["iam", "py", "assume role"], ["py", "raw", "sube"], ["raw", "ath", "lee"], ["ath", "glue", "catálogo"], ["ath", "cur", "CTAS"], ["raw", "pg", "copia local + COPY"], ["bud", "ath", "freno de costo"]],
        },
        "datos": [
            {"nombre": "Viajes de taxis amarillos de NYC (TLC), enero–marzo de 2024", "url": "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet", "nota": "Cambia el mes en la URL (2024-02, 2024-03). 3 archivos Parquet de ≈ 50, 50 y 60 MB. Datos públicos de la TLC."},
            {"nombre": "Catálogo de zonas de taxis", "url": "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv", "nota": "265 zonas con borough y service zone. Incluye valores literales `Unknown` y `N/A`."},
            {"nombre": "Clima histórico por hora (Open-Meteo)", "url": "https://archive-api.open-meteo.com/v1/archive?latitude=40.7128&longitude=-74.0060&start_date=2024-01-01&end_date=2024-03-31&hourly=temperature_2m,precipitation&timezone=America%2FNew_York", "nota": "JSON con 2 184 horas. Open-Meteo usa el punto de rejilla más cercano: la respuesta trae la latitud y la longitud reales."},
        ],
        "preguntate": [
            "¿Qué pasa si corro la ingesta **dos veces**? ¿Y si se corta a la mitad de un archivo de 60 MB?",
            "¿Qué significa **una fila** en cada tabla (grano)? ¿Cuántas debería haber y cómo lo compruebo contra la fuente?",
            "Si la TLC **republica marzo con correcciones**, ¿cómo lo detecto y cómo actualizo sin duplicar?",
            "¿Qué es un dato “limpio”? ¿Quién decide que una fila con distancia 0 sobra: tú, el negocio o los datos?",
            "¿Qué cuesta más en Athena: almacenar, consultar o **equivocarte y escanear todo**? ¿Cómo lo evito?",
            "¿Qué permisos mínimos necesita **tu script**? ¿Y tú en la consola? ¿Son los mismos?",
            "Si los datos fueran **100 veces más grandes**, ¿qué cambiarías primero?",
            "El clima de “NYC” es un solo punto: ¿qué supuestos haces al cruzarlo con cada viaje?",
            "¿Qué cuesta más: una base PostgreSQL **encendida sin usar** o un lago que **nadie consulta**? ¿Qué te dice eso de cuándo usar cada uno?",
        ],
        "misiones": [
            # ===================================================================== 0
            {"id": "arranque", "fase": "0 · Arranca y piensa primero", "titulo": "Arranque de sesión: tu terminal conectada a AWS", "tiempo": "5 min", "bloques": [
                {"t": "txt", "md": "Esto lo harás **cada vez que te sientes a trabajar**. Abre **la terminal de tu computador** (en VS Code: *Terminal → New Terminal*), **no** *CloudShell*, la terminal que AWS ofrece dentro de su consola: aquí nunca la usamos. `export` crea una [[Environment variable|variable de entorno]]: un valor con nombre que tu terminal recuerda **hasta que la cierres**. Aquí le dice a la CLI qué [[AWS CLI profile|perfil]] usar (una identidad con nombre guardada en `~/.aws/config`)."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Cada vez que te sientes a trabajar", "code": "cd ~/de-lab                       # tu carpeta de trabajo (la creaste en la Sala de máquinas)\naws sso login --profile admin     # se abre el navegador: confirma el inicio de sesión\nexport AWS_PROFILE=admin          # esta terminal usará el perfil admin (se olvida al cerrarla)\naws sts get-caller-identity       # debe mostrar tu cuenta; si falla, repite el login"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Solo la primera vez: la carpeta de esta misión", "code": "mkdir -p misiones/p01/docs        # -p crea también las carpetas intermedias y no falla si ya existen\ncd misiones/p01                   # desde aquí trabajas toda la misión"},
                {"t": "check", "md": "`get-caller-identity` imprime un JSON con tu `Account` (12 dígitos) y un `Arn` que contiene `AWSReservedSSO_AdministratorAccess`. Si dice *Token has expired*, repite el `aws sso login`."},
                {"t": "nota", "titulo": "Las siguientes sesiones", "md": "Después del Arranque, entra a la misión con `cd ~/de-lab/misiones/p01`. Los comandos de esta misión se escriben **desde esa carpeta**, salvo que el bloque diga otra cosa."},
            ]},
            {"id": "diseno", "fase": "0 · Arranca y piensa primero", "titulo": "Dibuja tu diseño y escribe tres alternativas", "tiempo": "15 min", "bloques": [
                {"t": "txt", "md": "Antes de abrir la consola, **dibuja**. En papel o en una pizarra: de dónde viene cada dato, dónde aterriza, cómo se consulta y cómo se borra."},
                {"t": "tarea", "md": "Crea el archivo `docs/diseno.md` (dentro de `~/de-lab/misiones/p01/`, con VS Code) y responde:\n\n- ¿Qué entra, qué sale y quién lo usa?\n- Tu **diagrama** (una foto del dibujo sirve).\n- **Tres alternativas** para la capa *curated*: la que harías tú, la más simple y la más “enterprise”. ¿Cuál esperas elegir y por qué?"},
                {"t": "ask", "md": "¿Qué parte de tu diseño es **la más frágil**? ¿Qué harías para que no te despierte a las 3 a.m.?"},
            ]},
            # ===================================================================== 1
            {"id": "bucket", "fase": "1 · Cimientos seguros", "titulo": "Crea el bucket del lake", "tiempo": "20 min", "bloques": [
                {"t": "txt", "md": "Un **bucket** de [[S3]] por proyecto: será tu [[Data lake|lago de datos]]. Su nombre es único en **todo el mundo** y, una vez creado, no se cambia. Aquí vivirán tres cosas: `raw/` (lo que llega), `curated/` (lo limpio) y `athena-results/` (resultados de consultas)."},
                {"t": "consola", "donde": "aws", "titulo": "Crear el bucket (S3)", "pasos": [
                    "Entra por tu portal de acceso (SSO) a la consola de AWS. Arriba a la derecha elige **us-east-1**.",
                    "Busca **S3 → Create bucket**. Tipo: **General purpose**.",
                    "Nombre: `delab-p01-<tus-iniciales>-<4 números>` (minúsculas, sin espacios). Anótalo: es tu `TU-BUCKET`.",
                    "**Object Ownership**: *ACLs disabled (recommended)*.",
                    "**Block Public Access**: deja las **4 casillas marcadas**.",
                    "**Bucket Versioning**: *Disable*. En un lago real suele activarse para recuperar objetos borrados; aquí lo apagamos para que el teardown sea simple (con versiones activas, borrar el bucket exige borrar también cada versión).",
                    "**Default encryption**: *SSE-S3* (claves administradas por S3). Si aparece *Bucket Key*, déjalo por defecto.",
                    "**Tags**: `project=delab` y `pipeline=p01` (sirven para ver costos por proyecto). **Create bucket**.",
                ]},
                {"t": "consola", "donde": "aws", "titulo": "Reglas de ciclo de vida (Management → Lifecycle rules)", "pasos": [
                    "**Create lifecycle rule** → nombre `abortar-subidas-incompletas` → alcance: *Apply to all objects* → acción: **Delete incomplete multipart uploads** a **1 día**.",
                    "Otra regla `expirar-resultados-athena` → alcance con filtro: prefijo `athena-results/` → acción: **Expire current versions of objects** a **7 días**.",
                ]},
                {"t": "check", "md": "En el bucket: pestaña *Permissions* → **Block all public access: On**; pestaña *Properties* → cifrado por defecto **SSE-S3**; pestaña *Management* → 2 reglas."},
                {"t": "cost", "md": "S3 cobra por GB-mes y por solicitudes. Con ≈ 0,5 GB son **centavos al mes**; el costo real aparece cuando algo se olvida durante meses."},
                {"t": "ask", "md": "Los datos de taxis son públicos. ¿Por qué **igual** bloqueamos el acceso público al bucket?"},
            ]},
            {"id": "iam", "fase": "1 · Cimientos seguros", "titulo": "Un rol de mínimo privilegio para tu script", "tiempo": "35 min", "bloques": [
                {"t": "txt", "md": """Tu script **no** debe correr como administrador. Crearás una **política** que solo permite lo necesario sobre tu bucket y un **rol** que tu usuario puede asumir. El script usará ese rol mediante un [[AWS CLI profile|perfil]] de la CLI (una identidad con nombre guardada en `~/.aws/config`): **cero llaves en disco**, y un error si intenta algo que no debe.

Esto es [[Least privilege|mínimo privilegio]] en la práctica."""},
                {"t": "consola", "donde": "aws", "titulo": "Política (IAM → Policies → Create policy)", "pasos": [
                    "Pestaña **JSON**, pega la política de abajo y **reemplaza `TU-BUCKET`** por tu bucket (dos veces).",
                    "**Next** → nombre `delab-p01-ingest-policy` → **Create policy**.",
                ]},
                {"t": "code", "lang": "json", "donde": "aws", "titulo": "delab-p01-ingest-policy (pégala en la pestaña JSON de la consola)", "code": POLICY},
                {"t": "nota", "titulo": "¿Por qué `s3:ListBucket`?", "md": "Parece raro dar permiso para listar si solo quieres escribir. Es porque, **sin `ListBucket`, S3 responde 403 (en vez de 404) cuando preguntas por un objeto que no existe**. Tu script necesita distinguir “no existe” de “no tengo permiso”."},
                {"t": "consola", "donde": "aws", "titulo": "Rol (IAM → Roles → Create role)", "pasos": [
                    "**Trusted entity type**: *AWS account* → *This account* → **Next**.",
                    "Busca y marca `delab-p01-ingest-policy` → **Next**.",
                    "Nombre del rol: `delab-p01-ingest-role` → **Create role**. Ábrelo y copia su **ARN**.",
                ]},
                {"t": "txt", "md": "`~/.aws/config` es un archivo de texto en tu carpeta personal (`~`). Ábrelo, pega el bloque **al final** y guarda. Cambia `TU_CUENTA` por tu número de cuenta de 12 dígitos (lo ves en `aws sts get-caller-identity`) o pega directamente el **ARN** que copiaste. `source_profile = admin` significa «usa mi sesión SSO para asumir este rol»."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Abre el archivo con VS Code", "code": "code ~/.aws/config      # si el comando `code` no existe, abre el archivo desde VS Code: File → Open File…"},
                {"t": "code", "lang": "ini", "donde": "archivo", "titulo": "Añade esto AL FINAL de ~/.aws/config (con tu número de cuenta)", "code": "[profile delab-p01]\nrole_arn = arn:aws:iam::TU_CUENTA:role/delab-p01-ingest-role\nsource_profile = admin\nregion = us-east-1"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Probar el rol (en tu terminal)", "code": "# Necesitas la sesión del Arranque. Si ves \"Token has expired\": aws sso login --profile admin\naws sts get-caller-identity --profile delab-p01     # --profile: usa ese perfil solo en este comando\naws s3 ls s3://TU-BUCKET/ --profile delab-p01     # vacío, pero sin error\naws s3 ls --profile delab-p01                      # ¡debe FALLAR! ¿por qué?"},
                {"t": "tarea", "md": "Intenta tres cosas que tu rol **no** debería poder hacer y **anota el mensaje de error** de cada una en `docs/iam.md`: (1) listar todos los buckets de la cuenta, (2) escribir en `curated/`, (3) borrar el bucket. Cambia `TU-BUCKET` en los comandos de abajo. Si alguna *funciona*, tu política es demasiado amplia (y tendrás que borrar lo que creó).", "lang": "bash", "donde": "local", "titulo": "Las tres pruebas (todas deben fallar con AccessDenied)", "code": "aws s3 ls --profile delab-p01                                                          # (1) listar todos los buckets\naws s3api put-object --bucket TU-BUCKET --key curated/prueba.txt --profile delab-p01   # (2) escribir fuera de raw/\naws s3 rb s3://TU-BUCKET --profile delab-p01                                           # (3) borrar el bucket"},
                {"t": "check", "md": "`get-caller-identity` muestra un `Arn` con `assumed-role/delab-p01-ingest-role/`. Las tres pruebas de arriba dan **AccessDenied**."},
                {"t": "hint", "niveles": [
                    "Si `aws s3 ls s3://TU-BUCKET/` da AccessDenied, revisa que el nombre del bucket en la política **coincida letra por letra** (en las dos líneas).",
                    "Si `get-caller-identity` falla con tu perfil, ¿funciona el perfil `admin`? Si no, `aws sso login --profile admin`.",
                    "Si el rol no puede ser asumido, mira la pestaña *Trust relationships* del rol: debe confiar en tu cuenta.",
                ]},
                {"t": "ask", "md": "¿Qué pasaría si la política dijera `s3:*` sobre `*`? ¿Quién debería poder borrar el bucket y en qué momento?"},
            ]},
            {"id": "athena-wg", "fase": "1 · Cimientos seguros", "titulo": "Workgroup de Athena con límite de escaneo", "tiempo": "20 min", "bloques": [
                {"t": "txt", "md": "Athena cobra por **datos escaneados**. Un `SELECT *` sin filtro sobre un lago grande puede costar mucho. Un **workgroup** te deja fijar dónde van los resultados y un **tope por consulta** que cancela lo que se pase."},
                {"t": "consola", "donde": "aws", "titulo": "Crear el workgroup (Athena → Workgroups → Create workgroup)", "pasos": [
                    "Nombre `delab-p01`. Motor: **Athena SQL**.",
                    "**Query result configuration**: *Customer managed* y ubicación `s3://TU-BUCKET/athena-results/`.",
                    "Si ves **Override client-side settings**, déjalo **desmarcado** (la Opción A lo necesita así; te explico por qué más adelante).",
                    "**Create workgroup**. Ábrelo → pestaña **Execution controls** → **Edit** → *Data scanned limit* de **1 GB** por consulta (la acción por defecto es **cancelar** la consulta).",
                    "Abre el **Query editor**, elige arriba a la derecha el workgroup `delab-p01`.",
                ]},
                {"t": "code", "lang": "sql", "donde": "athena", "titulo": "Primera consulta (pégala en el Query editor y pulsa Run)", "code": "SELECT current_date AS hoy, 1 + 1 AS dos;"},
                {"t": "cost", "md": "Tus 160 MB cuestan ≈ **0,0008 USD** por pasada completa. El tope no es por esta misión: es **un hábito** para cuando los datos sean grandes. Más adelante lo probarás bajándolo a propósito."},
                {"t": "check", "md": "La consulta devuelve una fila y en S3 aparece `athena-results/` con archivos nuevos."},
            ]},
            # ===================================================================== 2
            {"id": "py-setup", "fase": "2 · Ingesta en Python", "titulo": "Prepara el proyecto", "tiempo": "15 min", "bloques": [
                {"t": "txt", "md": "`uv` crea un [[Virtual environment|entorno virtual]] (la carpeta `.venv`) con las librerías **de esta misión**, sin tocar el Python de tu sistema. `.env` es un archivo de texto con una línea `NOMBRE=valor` por variable; `set -a; source .env; set +a` lo lee y deja cada línea como [[Environment variable|variable de entorno]] de **esta** terminal (`set -a` significa «exporta todo lo que definas»)."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Estructura y dependencias", "code": "cd ~/de-lab/misiones/p01\nuv init --bare                      # solo crea pyproject.toml\nuv add requests boto3 pyarrow \"psycopg[binary]\"   # las comillas evitan un error en zsh\nmkdir -p data docs sql              # data/ ya está en tu .gitignore\nprintf 'DELAB_BUCKET=TU-BUCKET\\nAWS_PROFILE=delab-p01\\n' > .env     # .env también está en tu .gitignore\nset -a; source .env; set +a         # carga las variables en esta terminal\necho $DELAB_BUCKET $AWS_PROFILE"},
                {"t": "nota", "titulo": "¿Variables de entorno en lugar de código?", "md": "El **nombre del bucket y el perfil** no son secretos, pero tampoco deben estar fijos en el código: así el mismo script sirve para otro bucket o entorno. Si haces la opción C, la **contraseña de tu base de datos** también vivirá **solo** en `.env` (Git lo ignora), nunca en el código. Cada vez que abras una terminal nueva, vuelve a ejecutar `set -a; source .env; set +a` desde esta carpeta. Ojo: `AWS_PROFILE=delab-p01` es el rol **limitado** de esta misión; cuando un comando de la terminal necesite permisos de administrador (por ejemplo, borrar archivos de `curated/` o eliminar el bucket al final) llevará `--profile admin`."},
                {"t": "check", "md": "El último comando imprime tu bucket y `delab-p01`."},
            ]},
            {"id": "py-ingest", "fase": "2 · Ingesta en Python", "titulo": "Escribe ingest.py: idempotente y con reintentos", "tiempo": "90 min", "bloques": [
                {"t": "txt", "md": """Este es el corazón de la misión. Tu script debe ser [[Idempotency|idempotente]] y traer **5 archivos** (3 de viajes, zonas y clima) y dejarlos en `raw/` con esta regla:

> **Correrlo dos veces deja el bucket exactamente igual. Si se interrumpe, no deja nada a medias visible.**

Piensa en cuatro preguntas: ¿cómo sé si ya lo traje? ¿cómo sé que la descarga está completa? ¿qué hago si la red falla? ¿qué pasa si la fuente publica una versión nueva?"""},
                {"t": "tarea", "md": "Guarda el esqueleto como `ingest.py` (en `~/de-lab/misiones/p01/`, con VS Code) y **completa los 7 TODO**. Hazlo por partes: primero `build_sources`, luego `main` con `--dry-run`, y al final la lógica de descarga.", "lang": "python", "donde": "archivo", "titulo": "ingest.py (esqueleto)", "code": SKELETON},
                {"t": "hint", "niveles": list(H_FP)},
                {"t": "hint", "niveles": list(H_SESSION)},
                {"t": "hint", "niveles": list(H_EXISTS)},
                {"t": "hint", "niveles": list(H_DOWNLOAD)},
                {"t": "ask", "md": "¿Por qué la **clave de S3** no debe incluir la fecha de hoy? ¿Qué se rompería para la idempotencia?"},
            ]},
            {"id": "py-run", "fase": "2 · Ingesta en Python", "titulo": "Córrelo dos veces (y rómpelo a propósito)", "tiempo": "30 min", "bloques": [
                {"t": "txt", "md": "`uv run python ingest.py` ejecuta tu script con el Python y las librerías **de este proyecto** (el entorno virtual). `--dry-run` solo muestra qué haría, sin tocar S3. Cuando funcione, viene la prueba de fuego: **dos corridas seguidas**."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Dos corridas seguidas (desde misiones/p01)", "code": "set -a; source .env; set +a      # solo si abriste una terminal nueva: recarga tus variables\nuv run python ingest.py --dry-run\nuv run python ingest.py --months 2024-01 2024-02 2024-03\nuv run python ingest.py --months 2024-01 2024-02 2024-03   # la segunda debe omitir todo\naws s3 ls s3://$DELAB_BUCKET/raw/ --recursive --human-readable --summarize"},
                {"t": "check", "md": "La **segunda corrida** imprime “ya estaba… omito” para los 5 archivos y las fechas de modificación en S3 **no cambian**. Los tamaños: enero **49 961 641** bytes, febrero **50 349 284**, marzo **60 078 280**, zonas **12 331**."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Trae una copia local para inspeccionarla (la usarás en varias misiones)", "code": "aws s3 sync s3://$DELAB_BUCKET/raw/ data/     # sync copia solo lo que falta; data/ no se sube a GitHub\nfind data -type f | sort"},
                {"t": "tarea", "md": "**Caos controlado.** Haz las tres pruebas y anota qué pasó en `docs/caos.md`:\n\n1. Corta el Wi-Fi (o `Ctrl+C`) a mitad de una descarga y vuelve a correr. ¿Queda algo a medias en S3?\n2. Cambia `ZONES_URL` por una dirección inexistente. ¿El error es claro?\n3. Corre con `AWS_PROFILE=admin` y luego con un perfil que no existe (comandos abajo). ¿Qué cambia?", "lang": "bash", "donde": "local", "titulo": "Para la prueba 3", "code": "# NOMBRE=valor delante de un comando solo vale para ese comando\nAWS_PROFILE=admin uv run python ingest.py --months 2024-01\nAWS_PROFILE=no-existe uv run python ingest.py --months 2024-01"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Guarda tu avance", "code": "git add . && git status       # '.' = esta carpeta (misiones/p01). .env, data/ y .venv/ no aparecen: los ignora .gitignore\ngit commit -m \"P01: ingesta idempotente de TLC, zonas y clima hacia S3 raw\"\ngit push"},
                {"t": "ask", "md": "¿Qué pasa si **dos personas** ejecutan el script al mismo tiempo? ¿Y si la TLC corrige el archivo de marzo la semana que viene?"},
            ]},
            # ===================================================================== 3
            {"id": "ddl-trips", "fase": "3 · Tablas raw en Athena", "titulo": "Registra los viajes como tabla externa", "tiempo": "30 min", "bloques": [
                {"t": "txt", "md": """Una **tabla externa** no mueve datos: le dice al catálogo (**Glue Data Catalog**) dónde están los archivos y qué forma tienen. Athena lee el esquema del catálogo y los datos de S3 cuando consultas.

Tu estructura `year=2024/month=01/` es [[Partitioning|particionado]] **estilo Hive**: cada carpeta es una partición. Pega cada sentencia en el *Query editor* de Athena."""},
                {"t": "code", "lang": "sql", "donde": "athena", "titulo": "01_raw_trips.sql (reemplaza TU-BUCKET; ejecuta UNA sentencia a la vez)", "code": ref("sql/01_raw_trips.sql")},
                {"t": "check", "md": "`SHOW PARTITIONS` lista **3 particiones**: `year=2024/month=01`, `02` y `03`."},
                {"t": "warn", "md": "Si ves `HIVE_BAD_DATA` con un tipo incompatible (por ejemplo *INT64 vs int*), el tipo de la tabla no coincide con el **tipo físico** del Parquet. Mira el esquema real de un archivo de la copia local que trajiste con `aws s3 sync` (en **tu terminal**):\n\n```bash local\nuv run python -c \"import pyarrow.parquet as pq; print(pq.read_schema('data/tlc_trips/year=2024/month=01/yellow_tripdata_2024-01.parquet'))\"\n```"},
                {"t": "nota", "titulo": "Mayúsculas y minúsculas", "md": "El Parquet tiene `VendorID`, `PULocationID` y `Airport_fee`. Athena **no distingue mayúsculas** en nombres de columna, por eso la tabla los define en minúsculas y aun así los encuentra."},
                {"t": "ask", "md": "¿Por qué `year` y `month` son **texto** y no número? (Pista: la carpeta se llama `month=01`.)"},
            ]},
            {"id": "ddl-dims", "fase": "3 · Tablas raw en Athena", "titulo": "Zonas (CSV) y clima (JSON crudo)", "tiempo": "30 min", "bloques": [
                {"t": "txt", "md": "El CSV de zonas trae texto entre comillas: se lee con `OpenCSVSerDe`, que entrega **todo como texto** (convertirás a número después). El JSON del clima lo dejas **tal cual llegó**, una línea de texto, y le pones forma al consultar: *schema-on-read*."},
                {"t": "code", "lang": "sql", "donde": "athena", "titulo": "02_raw_zones_weather.sql", "code": ref("sql/02_raw_zones_weather.sql")},
                {"t": "check", "md": "Ves las zonas 1, 264 y 265 (`EWR`, `Unknown`, `N/A`) y para el clima: zona horaria `America/New_York`, un desfase en segundos y **2184 horas**."},
                {"t": "tarea", "md": "En el editor de Athena, escribe una consulta que convierta ese JSON en **2184 filas** (`hora`, `temperatura`, `precipitación`) con `CROSS JOIN UNNEST` sobre los tres arreglos. Es la base de la tabla `curated_weather`."},
                {"t": "hint", "niveles": [
                    "`json_extract(line, '$.hourly.time')` devuelve un arreglo JSON. Con `CAST(... AS ARRAY(VARCHAR))` lo conviertes en un arreglo SQL.",
                    "`UNNEST` acepta **varios arreglos a la vez** y los recorre en paralelo: `CROSS JOIN UNNEST(a, b, c) AS t(x, y, z)`.",
                    "Mira la consulta de la tabla `curated_weather` más adelante: es la solución.",
                ]},
                {"t": "ask", "md": "¿Por qué **no** aplanar el JSON en Python antes de subirlo? ¿Qué ganas guardando el original y qué pierdes?"},
            ]},
            {"id": "raw-checks", "fase": "3 · Tablas raw en Athena", "titulo": "Conteos contra la fuente y reglas de limpieza", "tiempo": "40 min", "bloques": [
                {"t": "txt", "md": "Un pipeline no está terminado cuando “corre”, sino cuando **sus números cuadran con la fuente**. Primero compara filas; luego mide cuántas están rotas según cuatro reglas."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Cuenta las filas en tu copia local (la verdad de la fuente)", "code": "uv run python -c \"import glob, pyarrow.parquet as pq; [print(f.split('/')[-1], pq.read_metadata(f).num_rows) for f in sorted(glob.glob('data/**/*.parquet', recursive=True))]\""},
                {"t": "code", "lang": "sql", "donde": "athena", "titulo": "03_checks_raw.sql", "code": ref("sql/03_checks_raw.sql")},
                {"t": "check", "md": "Filas por mes: **2 964 624** · **3 007 526** · **3 582 628** (iguales a las del archivo local).\n\nReglas por mes (enero / febrero / marzo):\n\n- R1 fuera de mes: 18 / 15 / 23\n- R2 bajada antes que subida: 56 / 7 / 117\n- R3 total negativo: 35 504 / 36 080 / 44 311\n- R4 distancia ≤ 0: 60 371 / 68 225 / 87 168"},
                {"t": "tarea", "md": "**El freno de mano.** En la consola de AWS (Athena → Workgroups → `delab-p01` → *Edit*), baja el límite de escaneo a **10 MB**; en el editor de Athena ejecuta la consulta de reglas y comprueba que Athena **cancela** la consulta. Anota el mensaje y **vuelve a poner 1 GB**.\n\nDespués mira la fecha mínima de `tpep_pickup_datetime` en el archivo de enero: ¿qué te dice sobre la regla R1?"},
                {"t": "cost", "md": "Una consulta cancelada **también cobra** lo que alcanzó a escanear. El límite protege, pero no es gratis."},
                {"t": "ask", "md": "Cada fila mala puede ser un error de captura, un taxi mal calibrado o un caso real. **¿Quién decide qué es “limpio”: tú, el negocio o los datos?**"},
            ]},
            # ===================================================================== 4
            {"id": "reglas", "fase": "4 · Curated: tres caminos", "titulo": "Define “limpio” y documéntalo", "tiempo": "20 min", "bloques": [
                {"t": "tarea", "md": "Crea `docs/reglas.md` con las cuatro reglas **y tu postura** sobre cada fila eliminada:\n\n| R | Regla | Mi decisión |\n|---|---|---|\n| R1 | La subida cae dentro del mes del archivo | ¿borrar, apartar o marcar? |\n| R2 | La bajada no es anterior a la subida | |\n| R3 | `total_amount ≥ 0` | |\n| R4 | `trip_distance > 0` | |\n\nUna fila eliminada **sin rastro** es un riesgo: ¿cómo podrías auditar qué quitaste?"},
                {"t": "code", "lang": "sql", "donde": "athena", "titulo": "04_curated_select.sql (el SELECT que usarán las opciones A y B; aún no lo ejecutes: va dentro de los CTAS)", "code": SQL_SELECT},
                {"t": "nota", "titulo": "Qué hace este SELECT", "md": "Aplica R1–R4, renombra columnas (`pickup_ts`, `dropoff_ts`) y añade `trip_minutes` y `pickup_month`. Úsalo tal cual en A y en B para que la comparación sea justa."},
            ]},
            {"id": "opt-a", "fase": "4 · Curated: tres caminos", "titulo": "Opción A · Parquet particionado (CTAS)", "tiempo": "40 min", "bloques": [
                {"t": "txt", "md": "**CTAS** (*Create Table As Select*) ejecuta una consulta y **escribe el resultado** como una tabla nueva. Aquí produce archivos [[Parquet]] comprimidos (`ZSTD`) particionados por mes."},
                {"t": "code", "lang": "sql", "donde": "athena", "titulo": "Primero las dimensiones pequeñas (zonas y clima)", "code": ref("sql/07_ctas_dims.sql")},
                {"t": "code", "lang": "sql", "donde": "athena", "titulo": "05_ctas_parquet.sql", "code": ref("sql/05_ctas_parquet.sql")},
                {"t": "check", "md": "`SELECT pickup_month, count(*) FROM delab_p01.curated_trips_parquet GROUP BY 1 ORDER BY 1` devuelve **2 872 077 · 2 906 442 · 3 454 820** filas. En S3 ves `curated/trips_parquet/pickup_month=2024-01/…`."},
                {"t": "warn", "md": "Si el CTAS falla diciendo algo sobre `external_location` y el workgroup, es porque el workgroup **obliga** la ubicación de resultados (*Override client-side settings*). Desmárcalo en la pestaña *Settings*.\n\nSi lo vuelves a ejecutar, también falla: **CTAS no es idempotente**, el destino debe estar vacío. Para repetirlo: haz `DROP TABLE` en el editor de Athena y borra el prefijo desde **tu terminal** (con el perfil `admin`: el rol de la ingesta no puede tocar `curated/`):\n\n```bash local\naws s3 rm s3://TU-BUCKET/curated/trips_parquet/ --recursive --profile admin\n```"},
                {"t": "ask", "md": "Si la TLC republica marzo, ¿cómo reemplazarías **solo marzo** en esta tabla? ¿Cuántos pasos manuales hay y cuál es el riesgo si falla a la mitad?"},
            ]},
            {"id": "opt-b", "fase": "4 · Curated: tres caminos", "titulo": "Opción B · Tabla Apache Iceberg", "tiempo": "50 min", "bloques": [
                {"t": "txt", "md": """**[[Apache Iceberg]]** es un [[Open table format|formato de tabla abierto]]: sobre los mismos archivos Parquet añade **metadatos** que dan transacciones, *time travel*, borrados y cambios de esquema. Athena lo soporta con `table_type = 'ICEBERG'`.

Aquí particionas por `month(pickup_ts)`: es **partición oculta** (hidden partitioning), así que quien consulta usa fechas reales y no una columna técnica."""},
                {"t": "code", "lang": "sql", "donde": "athena", "titulo": "06_ctas_iceberg.sql", "code": ref("sql/06_ctas_iceberg.sql")},
                {"t": "check", "md": "`SELECT count(*) FROM delab_p01.curated_trips_iceberg` devuelve **9 233 339** (igual que la suma de la opción A)."},
                {"t": "code", "lang": "sql", "donde": "athena", "titulo": "08_iceberg_ops.sql · lo que A no puede hacer con facilidad", "code": ref("sql/08_iceberg_ops.sql")},
                {"t": "tarea", "md": "**Republica marzo en B** (en el editor de Athena). Con `DELETE` + `INSERT INTO … SELECT` (con el filtro `year = '2024' AND month = '03'`) reemplaza solo marzo. Luego:\n\n1. Consulta `\"curated_trips_iceberg$snapshots\"`: ¿cuántos snapshots hay y qué `operation` tiene cada uno?\n2. Con `FOR VERSION AS OF <snapshot_id>` cuenta las filas **antes** y **después**.\n3. Añade una columna con `ALTER TABLE … ADD COLUMNS`. ¿Se reescribieron datos?"},
                {"t": "hint", "niveles": [
                    "Cada sentencia de escritura crea un **snapshot** nuevo. El `INSERT` debe listar las columnas en el **mismo orden** que la tabla.",
                    "Para el `INSERT`, reutiliza el `SELECT` de `04_curated_select.sql` y añade `AND year = '2024' AND month = '03'` al `WHERE`.",
                    "El `snapshot_id` que necesitas está en `\"delab_p01\".\"curated_trips_iceberg$snapshots\"`; cópialo y pégalo en `FOR VERSION AS OF`.",
                ]},
                {"t": "cost", "md": "Cada escritura deja archivos y metadatos antiguos (para el *time travel*). En producción se limpian con `VACUUM` y se compactan con `OPTIMIZE`. En esta misión lo borra el teardown."},
                {"t": "ask", "md": "¿En qué situación **elegirías A en lugar de B**? Si no se te ocurre ninguna, vuelve a pensarlo: la respuesta honesta es parte de la reunión."},
            ]},
            {"id": "opt-c", "fase": "4 · Curated: tres caminos", "titulo": "Opción C (opcional) · Crea tu PostgreSQL en Amazon RDS", "tiempo": "35 min", "bloques": [
                {"t": "txt", "md": "La Opción C es **opcional** y es el contrapeso de A y B: en vez de un lago consultado con Athena, usas una base **relacional administrada**. [[Amazon RDS]] te presta un servidor [[PostgreSQL]] que AWS instala, respalda y actualiza; tú cargas datos y consultas con SQL. Es una de las bases más comunes en las empresas."},
                {"t": "cost", "md": "**RDS cobra por cada hora encendida**, aunque nadie la consulte: ≈ 0,02–0,03 USD/h con `db.t4g.micro` y 20 GiB (instancia + disco + IPv4 pública; precios de lista aproximados: confírmalos en la página de precios de RDS). Un día son centavos; **un mes olvidada, ≈ 15–20 USD**. Tu presupuesto de 10 USD te avisa, pero **no apaga nada**. Hazla en una sola sesión y **bórrala el mismo día** (teardown al final de la página)."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "1 · Una contraseña al azar, guardada solo en .env", "code": "cd ~/de-lab/misiones/p01\nprintf 'PGPASSWORD=%s\\n' \"$(openssl rand -hex 16)\" >> .env     # 32 caracteres al azar, añadidos a .env (hazlo UNA sola vez)\ngrep PGPASSWORD .env                                          # cópiala: la pegarás en la consola de AWS"},
                {"t": "consola", "donde": "aws", "titulo": "2 · Crear la base (RDS → Databases → Create database)", "pasos": [
                    "En la consola de AWS, región **us-east-1**: busca **RDS → Databases → Create database**. Elige **Standard create** y el motor **PostgreSQL** (con la versión que venga por defecto).",
                    "**Templates**: *Free tier* si aparece; si no, **Dev/Test**. Nunca *Production*: activa opciones caras.",
                    "**Settings**: identificador `delab-p01-pg`. **Credentials management**: *Self managed*; usuario `postgres` y, como contraseña, la que está en tu `.env` (RDS no admite algunos caracteres, como `/` o `@`: la hexadecimal sirve). **No** marques *Auto generate password*.",
                    "**Instance configuration**: *Burstable classes* → `db.t4g.micro`.",
                    "**Storage**: *General Purpose SSD (gp3)*, **20 GiB**, y **desmarca** *Enable storage autoscaling*.",
                    "**Availability**: *Single-AZ* (una sola instancia): una réplica en otra zona duplica el costo y aquí no la necesitas.",
                    "**Connectivity**: [[VPC]] *Default*; **Public access: Yes** (solo para este ejercicio: así tu computador llega a la base); *VPC security group*: **Create new** con el nombre `delab-p01-rds-sg`.",
                    "**Monitoring**: sin *Performance Insights* ni *Enhanced monitoring* (si ves *Database Insights*, deja el modo básico). **Additional configuration**: *Initial database name* `taxis`; copias automáticas con retención de **1 día** (o sin copias, si la consola te deja); **Deletion protection desactivada**.",
                    "**Tags**: `project=delab` y `pipeline=p01`. Si ves *Estimated monthly costs*, léelo. Pulsa **Create database**: tarda 5–10 minutos y el estado pasa de *Creating* a **Available**.",
                ]},
                {"t": "nota", "titulo": "Si la consola se ve distinta", "md": "AWS cambia nombres y pantallas con frecuencia: busca el campo equivalente. Lo que **no** cambia: motor PostgreSQL, la instancia más pequeña, sin réplica, acceso solo desde **tu IP** y **borrarla al terminar**."},
                {"t": "warn", "md": "**Public access = Yes** deja la base con dirección pública: lo que la protege es el *security group* (siguiente bloque) y la contraseña. En una empresa la base iría en una subred **privada**. No dejes la regla abierta a todo Internet **ni un minuto**."},
                {"t": "txt", "md": "Un [[Security group]] es el **cortafuegos** de la base: una lista de reglas que dice **quién puede entrar y por qué puerto**. PostgreSQL escucha en el puerto **5432**. Sin una regla de entrada, nadie llega. Tu regla: solo **tu IP**."},
                {"t": "consola", "donde": "aws", "titulo": "3 · Regla de entrada: solo tu IP", "pasos": [
                    "Cuando la base esté **Available**: RDS → **Databases** → `delab-p01-pg` → pestaña **Connectivity & security**. Copia el **Endpoint** (algo como `delab-p01-pg.xxxx.us-east-1.rds.amazonaws.com`) y haz clic en el grupo de **VPC security groups** (`delab-p01-rds-sg`).",
                    "Se abre EC2 → Security Groups. Pestaña **Inbound rules** → **Edit inbound rules**.",
                    "Deja **una sola regla**: *Type* **PostgreSQL** (TCP, puerto 5432) y *Source* **My IP**. Borra cualquier otra, sobre todo una con origen `0.0.0.0/0` (= todo Internet). **Save rules**.",
                ]},
                {"t": "warn", "md": "**Tu IP cambia** si cambias de Wi-Fi, reinicias el módem o enciendes una VPN. Si de pronto la conexión se queda colgada, vuelve a *Edit inbound rules* y elige **My IP** otra vez. **Nunca** lo «arregles» abriendo `0.0.0.0/0`."},
                {"t": "code", "lang": "text", "donde": "archivo", "titulo": "4 · Añade a tu .env (con el Endpoint que copiaste; PGPASSWORD ya está)", "code": "PGHOST=delab-p01-pg.xxxxxxxx.us-east-1.rds.amazonaws.com\nPGUSER=postgres\nPGDATABASE=taxis\nPGSSLMODE=require"},
                {"t": "txt", "md": "Las variables `PGHOST`, `PGUSER`, `PGPASSWORD`, `PGDATABASE` y `PGSSLMODE` tienen **nombres estándar**: `psycopg` y las herramientas de PostgreSQL las leen solas, así tu código nunca contiene un host ni una contraseña. `PGSSLMODE=require` **cifra** la conexión ([[Encryption|cifrado]] en tránsito): importa porque viaja por Internet. En un equipo real, la contraseña viviría en un gestor de secretos ([[Secrets Manager]])."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "5 · Prueba la conexión", "code": "set -a; source .env; set +a      # recarga .env: ahora incluye las variables PG...\nuv run python -c \"import psycopg; print(psycopg.connect().execute('SELECT version()').fetchone()[0])\""},
                {"t": "check", "md": "En RDS la instancia dice **Available** y el comando imprime una línea que empieza con `PostgreSQL` y un número de versión."},
                {"t": "warn", "md": "**Si falla:**\n\n- Se queda **colgado** unos segundos y termina en *timeout*: casi siempre es el *security group* (¿tu IP cambió? ¿VPN?) o *Public access* en *No*.\n- *password authentication failed*: la contraseña de `.env` no es la que pusiste en RDS (puedes cambiarla en *Modify → New master password*).\n- *could not translate host name*: revisa `PGHOST` (sin espacios ni `https://`).\n- Algo de *SSL* o *encryption*: confirma `PGSSLMODE=require` y recarga `.env`."},
                {"t": "ask", "md": "¿Por qué la contraseña vive en `.env` y no en el código? ¿Qué pasaría si subieras tu `.env` a GitHub **con la base aún encendida y pública**?"},
            ]},
            {"id": "opt-c-carga", "fase": "4 · Curated: tres caminos", "titulo": "Opción C · Carga enero con Python (COPY)", "tiempo": "35 min", "bloques": [
                {"t": "txt", "md": "Llevarás los viajes de **enero** (≈ 3 millones de filas) de tu copia local `data/` a PostgreSQL con `COPY`, la vía rápida de carga masiva: un solo flujo en vez de un `INSERT` por fila. Solo cargas las columnas que necesitan Q1 y Q3. Tu script debe ser **idempotente**: correrlo dos veces deja la tabla igual. Requisito: la copia `data/` que trajiste con `aws s3 sync` en *Córrelo dos veces*."},
                {"t": "tarea", "md": "Guarda el esqueleto como `pg_load.py` (en `misiones/p01/`, con VS Code) y **completa los 3 TODO**. Las tablas ya están definidas: léelas, es SQL de PostgreSQL (`numeric` para dinero, `timestamp`, `date`).", "lang": "python", "donde": "archivo", "titulo": "pg_load.py (esqueleto)", "code": PG_SKELETON},
                {"t": "hint", "niveles": list(H_PG_CONN)},
                {"t": "hint", "niveles": list(H_PG_IDEM)},
                {"t": "hint", "niveles": list(H_PG_ROWS)},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Cárgalo, mide y vuelve a correrlo", "code": "uv run python pg_load.py       # solo enero (≈ 3 M de filas). Anota los segundos que imprime\nuv run python pg_load.py       # ¡otra vez! debe dejar la tabla con las MISMAS filas"},
                {"t": "check", "md": "Imprime **265** zonas y **2 964 624** filas para `2024-01` (las mismas del Parquet). La segunda corrida imprime los mismos números (no el doble)."},
                {"t": "nota", "titulo": "¿Y los tres meses?", "md": "Por defecto cargas **solo enero**: la ficha compara C con A y B **con los mismos datos** (enero). Si quieres los tres meses, corre esto en **tu terminal** (tarda ≈ 3 veces más y cabe de sobra en los 20 GiB):\n\n```bash local\nuv run python pg_load.py 2024-01 2024-02 2024-03\n```"},
                {"t": "ask", "md": "Si `pg_load.py` se corta a la mitad del `COPY`, ¿quedan filas a medias en la tabla? Pista: ¿dónde empieza y dónde termina la **transacción**?"},
            ]},
            {"id": "opt-c-sql", "fase": "4 · Curated: tres caminos", "titulo": "Opción C · SQL en PostgreSQL: curated, Q1, Q3 y el plan", "tiempo": "40 min", "bloques": [
                {"t": "txt", "md": "Con los datos cargados haces en PostgreSQL lo mismo que en Athena: la capa *curated* con las **mismas reglas R1–R4** y las respuestas Q1 y Q3. Para ejecutar archivos `.sql` desde tu terminal y **medir el tiempo** usarás un script pequeño. No hace falta escribirlo: cópialo tal cual."},
                {"t": "code", "lang": "python", "donde": "archivo", "titulo": "pg_query.py (cópialo tal cual en misiones/p01/)", "code": PG_QUERY},
                {"t": "nota", "titulo": "De Athena (Trino) a PostgreSQL: lo que cambia", "md": "| Athena (Trino) | PostgreSQL |\n|---|---|\n| `hour(ts)` | `extract(hour FROM ts)` |\n| `date_format(ts, '%Y-%m')` | `to_char(ts, 'YYYY-MM')` |\n| `date_add('month', 1, d)` | `d + interval '1 month'` |\n| `date_diff('minute', a, b)` | `extract(epoch FROM b - a) / 60` |\n| `date_trunc('hour', ts)` | igual |\n| `round(x, 2)` | igual si `x` es `numeric`; con `double precision` falla: usa `x::numeric` |\n\nLas **funciones de ventana** (`rank() OVER (PARTITION BY ...)`) son iguales."},
                {"t": "tarea", "md": "**1 · La capa curated.** Guarda esto como `sql/pg_curated.sql`, completa los huecos `___` (las reglas R1–R4 que ya conoces; en PostgreSQL, `fecha + interval '1 month'` suma un mes) y ejecútalo desde tu terminal.", "lang": "sql", "donde": "postgres", "titulo": "sql/pg_curated.sql", "code": PG_CURATED_SKEL},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Ejecutar un .sql contra tu base", "code": "set -a; source .env; set +a      # solo si abriste una terminal nueva\nuv run python pg_query.py sql/pg_curated.sql"},
                {"t": "check", "md": "`curated_trips` tiene **2 872 077** filas con `pickup_month = 2024-01` (las mismas que tu tabla A para enero)."},
                {"t": "tarea", "md": "**2 · Q1 y Q3.** Guarda esto como `sql/pg_queries.sql`, completa el hueco de Q3 (en PostgreSQL no existe `hour()`: mira la tabla de arriba) y ejecútalo con `pg_query.py`. Corre **dos veces** y anota la **segunda**.", "lang": "sql", "donde": "postgres", "titulo": "sql/pg_queries.sql", "code": PG_QUERIES_SKEL},
                {"t": "check", "md": "Q1 de enero: Manhattan **58 583 728,87** y Queens **18 625 369,72**, igual que en Athena. Q3: el mismo top‑3 por borough que obtienes en A con `WHERE pickup_month = '2024-01'`."},
                {"t": "tarea", "md": "**3 · Mira el plan.** Guarda las sentencias de abajo como `sql/pg_plan.sql`, ejecútalas y compara los dos planes del primer `EXPLAIN`: ¿qué cambió y por qué? ¿Ayuda el índice al tercer `EXPLAIN` (la consulta analítica)?", "lang": "sql", "donde": "postgres", "titulo": "sql/pg_plan.sql", "code": PG_PLAN},
                {"t": "check", "md": "Antes del índice, el plan de la consulta selectiva muestra **Seq Scan** sobre `curated_trips` (lee la tabla entera); después, **Index Scan** o **Bitmap Index Scan**, y el *Execution Time* baja de forma notable. En el `EXPLAIN` analítico **sigue habiendo Seq Scan**."},
                {"t": "nota", "titulo": "Un índice no es magia", "md": "Un [[Index]] es como el índice de un libro: te lleva directo a las filas de un filtro **selectivo** sin leer toda la tabla. Eso brilla en el mundo [[OLTP vs OLAP|OLTP]] (pocas filas, muchas veces). Q1 y Q3 recorren **casi todas** las filas: ahí gana leer **solo las columnas necesarias** de forma masiva, justo el [[Columnar storage|almacenamiento columnar]] de Parquet. Y *Seq Scan* no es un error: a veces es el mejor [[Query plan|plan]]."},
                {"t": "cost", "md": "Anota **todo lo de C** en tu ficha (filas, segundos de carga, tiempos de Q1 y Q3, costo por hora) y **borra la instancia hoy mismo**: es el primer ítem del teardown. Si necesitas medir otro día, créala de nuevo: son ≈ 10 minutos y sale más barato que dejarla encendida (≈ 15–20 USD al mes)."},
                {"t": "ask", "md": "Si PostgreSQL responde Q1 en segundos, ¿**por qué usaría alguien Athena**? ¿Y por qué no usarías PostgreSQL para todo? Piensa en 10 TB, en 50 analistas y en la factura a fin de mes."},
            ]},
            # ===================================================================== 5
            {"id": "q1", "fase": "5 · Preguntas del cliente", "titulo": "Q1 · ¿Cuánto ingreso genera cada borough por mes?", "tiempo": "20 min", "bloques": [
                {"t": "tarea", "md": "En el editor de Athena, completa los huecos `___`. Usa la tabla de la opción A.", "lang": "sql", "donde": "athena", "titulo": "Q1", "code": MD_Q1_SKEL},
                {"t": "check", "md": "Los totales por mes suman **78 486 550,10** (ene), **79 050 628,33** (feb) y **95 891 176,82** (mar). Manhattan en enero: **58 583 728,87**. Queens (aeropuertos) en enero: **18 625 369,72**."},
                {"t": "ask", "md": "Aparecen boroughs llamados `Unknown` y `N/A`. ¿Qué haces con ellos: los quitas, los dejas, los explicas? ¿Qué diría el negocio?"},
            ]},
            {"id": "q2", "fase": "5 · Preguntas del cliente", "titulo": "Q2 · ¿La lluvia cambia las propinas?", "tiempo": "30 min", "bloques": [
                {"t": "txt", "md": "Solo cuentan los viajes **pagados con tarjeta** (`payment_type = 1`): las propinas en efectivo no se registran. Compara la propina **ponderada** (suma de propinas / suma de tarifas) con y sin lluvia."},
                {"t": "tarea", "md": "En el editor de Athena, completa los huecos `___`.", "lang": "sql", "donde": "athena", "titulo": "Q2", "code": MD_Q2_SKEL},
                {"t": "check", "md": "Sin lluvia: **5 914 148** viajes y **22,51 %**. Con lluvia: **1 282 243** viajes y **22,56 %**. La diferencia es de unas **centésimas**: la intuición “con lluvia se da más propina” **no** aparece en los datos."},
                {"t": "tarea", "md": "En Athena, calcula también el **promedio simple de las proporciones por viaje** (`avg(tip_amount / fare_amount)`). ¿Da lo mismo? ¿Por qué no? ¿Cuál preferirías para informar a Ana?"},
                {"t": "hint", "niveles": [
                    "Una propina del 100 % sobre un viaje de 3 USD pesa igual que una del 20 % sobre uno de 80 USD si promedias proporciones. ¿Es justo?",
                    "Piensa en qué responde cada fórmula: “¿cuánto de **cada dólar de tarifa** vuelve como propina?” frente a “¿cuál es la propina típica **por viaje**?”.",
                    "Con tus números, ¿cuál tiene sentido para el negocio? Justifica en `docs/q2.md`.",
                ]},
                {"t": "ask", "md": "Aunque no haya diferencia, ¿qué **otro factor** podría confundir la comparación (hora del día, zona, día de la semana)? ¿Cómo lo controlarías?"},
            ]},
            {"id": "q3", "fase": "5 · Preguntas del cliente", "titulo": "Q3 · ¿Cuáles son las horas pico de cada borough?", "tiempo": "30 min", "bloques": [
                {"t": "tarea", "md": "En el editor de Athena, completa los huecos `___` con una [[Window function|función de ventana]]. Luego prueba con `row_number()`, `rank()` y `dense_rank()` y **compara cuántas filas devuelve cada una**.", "lang": "sql", "donde": "athena", "titulo": "Q3", "code": MD_Q3_SKEL},
                {"t": "check", "md": "Manhattan: horas **18, 17, 19**. Queens: **16, 19, 15**. Brooklyn: **8, 7, 9**. Bronx: **7, 8, 9**. Con `rank()` el resultado tiene **25 filas**: hay empates en EWR y Staten Island."},
                {"t": "ask", "md": "Con un **empate** en el tercer lugar, ¿qué respuesta es la correcta? ¿Cuál es *determinista*? ¿Qué le contarías a quien usa tu tabla?"},
            ]},
            # ===================================================================== 6
            {"id": "medir", "fase": "6 · Mide y decide", "titulo": "Mide: tres consultas, tres opciones", "tiempo": "55 min", "bloques": [
                {"t": "txt", "md": """Toca comparar con **números tuyos** (medir antes de decidir es [[FinOps]] en pequeño). Define tres consultas de medición y córrelas en cada opción:

- **M1** · ingresos por borough y mes (**3 meses**) = tu Q1.
- **M2** · lo mismo, **solo marzo** (¿se nota la [[Partition pruning|poda de particiones]]?).
- **M3** · horas pico por borough (**funciones de ventana**) = tu Q3.

Corre además M1 y M2 sobre la **tabla raw** (aplicando tú mismo las reglas R1–R4): será tu línea base."""},
                {"t": "code", "lang": "sql", "donde": "athena", "titulo": "09_measure.sql (versión para la opción A; M1e y M3e, al final, son para comparar con C)", "code": ref("sql/09_measure.sql")},
                {"t": "consola", "donde": "athena", "titulo": "Cómo leer la medición en Athena", "pasos": [
                    "Debajo del resultado, abre **Query stats**: ahí están **Data scanned** y **Run time**.",
                    "Antes de medir, **desactiva *Reuse query results*** (si aparece); si no, la segunda corrida escanea 0 bytes y la comparación no vale.",
                    "Corre cada consulta **dos veces** y anota la segunda (la primera puede incluir tiempos de arranque).",
                    "Para B, cambia la tabla y filtra marzo con `pickup_ts >= TIMESTAMP '2024-03-01 00:00:00' AND pickup_ts < TIMESTAMP '2024-04-01 00:00:00'`.",
                ]},
                {"t": "code", "lang": "python", "donde": "archivo", "titulo": "Costo estimado a partir de los bytes escaneados (guárdalo como costo.py)", "code": "def costo_athena(bytes_escaneados: float) -> float:\n    \"\"\"≈ 5 USD por TB escaneado, con mínimo de 10 MB por consulta (precio de lista: confirma el tuyo).\"\"\"\n    return max(bytes_escaneados, 10 * 1024**2) / 1024**4 * 5\n\nprint(f\"{costo_athena(120e6):.6f} USD\")   # ejemplo: 120 MB"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Ejecuta costo.py", "code": "uv run python costo.py"},
                {"t": "nota", "titulo": "Si hiciste la opción C (PostgreSQL)", "md": "Compara **peras con peras**: C solo tiene **enero**. En Athena corre **M1e y M3e** (las mismas consultas filtradas a enero, con las mismas reglas R1–R4: están al final de `09_measure.sql`). En PostgreSQL, desde **tu terminal**, corre dos veces y anota la segunda:\n\n```bash local\nuv run python pg_query.py sql/pg_queries.sql\n```\n\n*Datos escaneados* no aplica a PostgreSQL (`n/a`). Lo comparable es el **tiempo**, el **tiempo de preparar los datos** (CTAS en A y B; carga más curated en C) y el **costo por hora** de tener la base encendida."},
                {"t": "tarea", "md": "Rellena la **ficha de trade-offs** (más abajo, en *Punto de decisión*) con tus números reales. Si una celda no aplica (por ejemplo, *datos escaneados* en C), escribe `n/a` y explica por qué en tu ADR."},
                {"t": "warn", "md": "Compara **peras con peras**: misma consulta, mismos datos, misma región y con el caché de resultados desactivado."},
                {"t": "ask", "md": "¿**Por qué** una consulta sobre la tabla curada escanea menos que sobre la raw si los datos son casi los mismos? Pista: ¿qué columnas necesita leer cada una para dar la misma respuesta?"},
            ]},
            {"id": "reto-tz", "fase": "6 · Mide y decide", "titulo": "Reto opcional · ¿el cruce con el clima es exacto?", "tiempo": "40 min", "bloques": [
                {"t": "txt", "md": """Cruzaste cada viaje con el clima de **su hora de subida**. Pero un cruce por hora es tan bueno como sus **relojes**. Revisa:

- Los viajes de la TLC están en hora **local de NYC**.
- El JSON del clima trae `timezone`, `timezone_abbreviation` y `utc_offset_seconds`.
- En 2024 NYC cambió al horario de verano el **10 de marzo**."""},
                {"t": "tarea", "md": "Descarga el **mismo periodo en UTC** (`timezone=UTC`, con `end_date=2024-04-01` para cubrir el borde) y **verifica con datos**: ¿las horas del JSON de Nueva York están alineadas con la hora local real durante **todo** marzo? Compara la temperatura de ambas series.\n\nEscribe en `docs/reloj.md` qué hipótesis probaste, qué encontraste y **qué harías en un pipeline real** (¿en qué zona horaria guardarías los datos?).", "lang": "text", "donde": "url", "titulo": "La misma API del clima, pero en UTC", "code": "https://archive-api.open-meteo.com/v1/archive?latitude=40.7128&longitude=-74.0060&start_date=2024-01-01&end_date=2024-04-01&hourly=temperature_2m,precipitation&timezone=UTC"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Bájala a un archivo (data/ no se sube a GitHub)", "code": "curl -s \"https://archive-api.open-meteo.com/v1/archive?latitude=40.7128&longitude=-74.0060&start_date=2024-01-01&end_date=2024-04-01&hourly=temperature_2m,precipitation&timezone=UTC\" -o data/weather_utc.json"},
                {"t": "hint", "niveles": [
                    "Compara la serie de Nueva York con la de UTC desplazada: ¿5 horas de diferencia en **todas** las fechas?",
                    "En Nueva York la diferencia con UTC es de 5 horas en invierno y 4 en verano. ¿La serie la cambia el 10 de marzo?",
                    "En Trino/Athena: `CAST(with_timezone(ts, 'UTC') AT TIME ZONE 'America/New_York' AS timestamp)` convierte de UTC a hora local con horario de verano.",
                ]},
                {"t": "ask", "md": "¿Por qué muchos equipos **guardan siempre en UTC** y convierten a hora local solo al mostrar?"},
            ]},
            # ===================================================================== 7
            {"id": "docs", "fase": "7 · Cierra bien", "titulo": "README, diagrama, ADR y commits", "tiempo": "30 min", "bloques": [
                {"t": "txt", "md": "Un pipeline sin documentación es un acertijo. Deja el repositorio listo para que **otra persona** lo reproduzca y entienda tus decisiones."},
                {"t": "tarea", "md": "Crea o completa:\n\n- `README.md` de la misión: qué hace, cómo correrlo (los comandos exactos), arquitectura (tu diagrama) y **resultados de Q1–Q3**.\n- `docs/adr-001-formato-curated.md` con la plantilla de abajo.\n- Un historial de commits con **mensajes que expliquen el porqué** (al menos 8).", "lang": "markdown", "donde": "archivo", "titulo": "Plantilla ADR", "code": ADR},
                {"t": "check", "md": "`git log --oneline` cuenta la historia de tu misión; el README permite a otra persona correr `ingest.py` sin preguntarte nada."},
            ]},
        ],
        "decision": {
            "titulo": "¿En qué formato dejas los datos curados?",
            "contexto": "Las tres opciones **funcionan**. La pregunta es cuál elegirías **para quién, con qué volumen y con qué riesgo**. Responde con tus mediciones, no con opiniones.",
            "opciones": [
                {"id": "A", "nombre": "Parquet particionado (CTAS)", "desc": "Archivos Parquet comprimidos organizados en carpetas por mes. El caballo de batalla de los lagos de datos.", "pros": "Simple, barato y legible por casi cualquier motor (Athena, Spark, Trino, Snowflake).", "contras": "Sin transacciones: reemplazar un mes es borrar archivos y particiones a mano; cambiar el esquema es frágil."},
                {"id": "B", "nombre": "Tabla Iceberg en Athena", "desc": "Parquet más metadatos de tabla: snapshots, borrados, MERGE, *time travel* y evolución de esquema.", "pros": "Reemplazar un mes con DELETE + INSERT atómico; *time travel*; varios motores pueden leerla.", "contras": "Más piezas que mantener (compactación, limpieza de snapshots); cada escritura deja archivos viejos."},
                {"id": "C", "nombre": "PostgreSQL en Amazon RDS (opcional)", "desc": "Una base relacional **administrada**: cargas los datos en tablas y consultas con SQL clásico, sin pasar por el lago.", "pros": "Muy familiar; SQL completo, índices y transacciones ([[ACID]]); ideal para datos que cambian fila a fila y para consultas puntuales.", "contras": "Cobra **por hora encendida** aunque nadie consulte; no escala como un lago (una máquina, un disco); lee filas completas, así que los escaneos analíticos grandes son lentos; exige cuidar la red (*security group*), la contraseña y el borrado."},
            ],
            "instruccion": "Corre las mismas consultas en A y B (y en C si puedes) y anota lo que muestra cada motor. **En C solo cargaste enero:** para comparar con justicia usa en A y B las consultas **M1e y M3e** (enero, mismas reglas R1–R4). Si una celda no aplica (por ejemplo, *datos escaneados* en C), escribe `n/a` y explica por qué en tu ADR.",
            "filas": [
                "Datos escaneados · **M1** (3 meses)",
                "Datos escaneados · **M2** (solo marzo)",
                "Tiempo de ejecución · **M3** (ventanas)",
                "Tiempo de **M1e** y **M3e** (solo enero: la base común de A, B y C)",
                "Tiempo de **preparar** la capa curated (CTAS en A y B; carga + curated en C) y filas resultantes",
                "Costo estimado de las 3 consultas (USD)",
                "Costo por **hora encendido sin usar** (USD/h) y en un mes",
                "Pasos para **reemplazar marzo** con datos corregidos",
                "Qué pasa si **añades una columna** nueva",
                "Tu veredicto en una frase",
            ],
        },
        "cierre": {
            "entrega": [
                "**Bucket seguro:** acceso público bloqueado, cifrado por defecto y reglas de ciclo de vida.",
                "**Ingesta idempotente con reintentos:** `ingest.py` corre dos veces sin cambiar nada y valida el tamaño de lo descargado.",
                "**Mínimo privilegio:** política y rol sin comodines; perfil de la CLI sin llaves y pruebas de lo que **no** puede hacer.",
                "**Capa raw** con la estructura `raw/tlc_trips/year=…/month=…/`, `raw/taxi_zones/` y `raw/weather/`.",
                "**Tablas raw** cuyos conteos coinciden con la fuente (2 964 624 · 3 007 526 · 3 582 628).",
                "**Curated A + B** con las reglas R1–R4 documentadas y las filas coinciden entre ambas (9 233 339).",
                "**Ficha de trade-offs** con mediciones reales de datos escaneados, tiempo y pasos para reemplazar un mes (y, si hiciste C, con **los mismos meses y reglas** que A y B y con su costo por hora).",
            "**Opción C (opcional):** PostgreSQL en RDS con `pg_load.py` idempotente, Q1 y Q3, y el `EXPLAIN` de tu índice; contraseña solo en `.env` y regla de entrada solo desde tu IP.",
                "**Tres respuestas de negocio** (Q1–Q3) con sus consultas.",
                "**README + diagrama + ADR + historial de commits** con mensajes útiles.",
                "**Teardown verificado** (todo lo de abajo; la base RDS, **el mismo día** en que la creas).",
            ],
            "teardown": [
                {"t": "Guarda tus evidencias: números de *Data scanned*, tus tiempos de la opción C, capturas de consola y el ADR **en el repositorio**. Después de borrar no podrás recuperarlas."},
                {"t": "**RDS (si hiciste la opción C): hazlo primero, es lo único de la misión que cobra por hora.** En la **consola de AWS** → RDS → *Databases* → selecciona `delab-p01-pg` → *Actions* → **Delete**. **Desmarca** *Create final snapshot* y *Retain automated backups*, marca la casilla de confirmación y escribe `delete me`. Si no te deja, desactiva antes *Deletion protection* (*Modify*)."},
                {"t": "**RDS · comprueba:** cuando la instancia desaparezca de *Databases*, abre *Snapshots* (pestañas *Manual* y *System*) y borra cualquier copia de `delab-p01-pg`. Un snapshot olvidado también se factura."},
                {"t": "**Consola de AWS** → EC2 → *Security Groups*: elimina `delab-p01-rds-sg`. Solo te dejará **después** de borrar la instancia."},
                {"t": "Tu terminal: olvida las variables de la base y quita sus líneas de `.env` (así no queda ninguna contraseña en disco).", "lang": "bash", "donde": "local", "titulo": "Quitar las variables PG…", "code": "cd ~/de-lab/misiones/p01\nunset PGHOST PGUSER PGPASSWORD PGDATABASE PGSSLMODE      # las olvida en esta terminal\ngrep -v '^PG' .env > .env.nuevo && mv .env.nuevo .env     # reescribe .env sin las líneas que empiezan con PG\ngrep -c '^PG' .env                                        # debe imprimir 0"},
                {"t": "Athena: elimina tablas y base de datos (las tablas externas no borran los datos de S3; eso lo hace el paso siguiente).", "lang": "sql", "donde": "athena", "titulo": "Athena", "code": "DROP TABLE IF EXISTS delab_p01.raw_tlc_trips;\nDROP TABLE IF EXISTS delab_p01.raw_taxi_zones;\nDROP TABLE IF EXISTS delab_p01.raw_weather_json;\nDROP TABLE IF EXISTS delab_p01.curated_zones;\nDROP TABLE IF EXISTS delab_p01.curated_weather;\nDROP TABLE IF EXISTS delab_p01.curated_trips_parquet;\nDROP TABLE IF EXISTS delab_p01.curated_trips_iceberg;\nDROP DATABASE IF EXISTS delab_p01;"},
                {"t": "S3: vacía y elimina el bucket completo (usa tu perfil `admin`).", "lang": "bash", "donde": "local", "titulo": "S3", "code": "cd ~/de-lab/misiones/p01\nset -a; source .env; set +a     # recarga DELAB_BUCKET (por si abriste una terminal nueva)\naws s3 rm s3://$DELAB_BUCKET --recursive --dryrun --profile admin    # mira qué borraría\naws s3 rb s3://$DELAB_BUCKET --force --profile admin"},
                {"t": "**Consola de AWS** → Athena → Workgroups: selecciona `delab-p01` y pulsa **Delete**."},
                {"t": "**Consola de AWS** → Glue → Databases: comprueba que la base `delab_p01` **ya no existe**."},
                {"t": "**Consola de AWS** → IAM (higiene, no cuesta): elimina el rol `delab-p01-ingest-role` y la política `delab-p01-ingest-policy`. Después quita el bloque `[profile delab-p01]` de `~/.aws/config`."},
                {"t": "Local: borra los datos descargados.", "lang": "bash", "donde": "local", "titulo": "Local", "code": "rm -rf ~/de-lab/misiones/p01/data"},
                {"t": "**Mañana**, revisa *Billing → Bills* o *Cost Explorer* (consola de AWS): no debe aparecer ningún cargo nuevo de S3, de Athena **ni de RDS**. Anota el costo total de la misión en tu README."},
            ],
            "retro": [
                "¿Qué decisión de diseño cambiarías si empezaras de cero? ¿Por qué?",
                "¿Qué te sorprendió en los números (datos escaneados, filas eliminadas, costo)?",
                "¿Qué concepto sientes que aún no podrías explicar sin mirar tus notas?",
            ],
            "pitch": {
                "guia": "En 30 segundos explica **qué hace tu ingesta y por qué es seguro correrla dos veces**.",
                "ejemplo": "Mi script compara una huella de la fuente (ETag) con la que guardé como metadato en S3. Si coincide, no hace nada; si no, descarga, valida el tamaño y sube. Como la clave es siempre la misma, correrlo otra vez nunca duplica...",
            },
            "practica": [
                {"en": "What does it mean for a data ingestion to be idempotent, and how did you achieve it?", "es": "¿Qué significa que una ingesta sea idempotente y cómo lo lograste?"},
                {"en": "Why would you store data as Parquet instead of CSV for analytics?", "es": "¿Por qué guardarías datos como Parquet y no como CSV para analítica?"},
                {"en": "How does partitioning reduce cost in a query engine like Athena? When can it hurt?", "es": "¿Cómo reduce costo el particionado en un motor como Athena? ¿Cuándo puede perjudicar?"},
                {"en": "When would you choose Apache Iceberg over plain Parquet files, and when would you not?", "es": "¿Cuándo elegirías Apache Iceberg frente a archivos Parquet simples y cuándo no?"},
                {"en": "When would you pick a managed relational database such as Amazon RDS for PostgreSQL over a data lake queried with Athena, and what does it cost to leave it running?", "es": "¿Cuándo elegirías una base relacional administrada como Amazon RDS para PostgreSQL en vez de un lago de datos consultado con Athena, y cuánto cuesta dejarla encendida?"},
            ],
            "reunion": """En el **oral de cierre (20 min)** vas a:

1. **Mostrar** (3 min): tu repositorio, `ingest.py` corriendo por segunda vez y el bucket vacío después del teardown (y, si hiciste C, la lista de bases de RDS vacía).
2. **Responder** (≈ 12 min): preguntas abiertas sobre tu ingesta, tus permisos, tus mediciones y tu decisión de formato.
3. **Transferir** (≈ 5 min): tu evaluador cambiará una condición (volumen, costo, latencia) y te pedirá que rediseñes en voz alta.

**Trae abiertos:** tu ficha de trade-offs, tu ADR y la política IAM. **No traigas** respuestas memorizadas: trae tus números.""",
        },
    },

    # =========================================================================================
    "evaluador": {
        "resumen": """Misión de apertura: el estudiante ve **todo el ciclo** (ingesta → raw → curated → consultas → teardown) en pequeño. **Prioriza** idempotencia, mínimo privilegio y la **decisión medida** entre A/B/C.

No exijas un Iceberg perfecto: exige que sepa **cuándo** lo elegiría y cuándo no. Antes de la reunión revisa: repositorio, README, ADR y evidencias de teardown (≈ 20 min). La ficha de trade-offs la verás en su pantalla durante la reunión.

**Este es un ejemplo de “no hay una sola solución”:** si elige C (PostgreSQL en RDS) con buenos argumentos y mediciones, es válido. Lo que no es válido es elegir sin medir.

**C es opcional.** Si la hizo, comprueba tres cosas: que su comparación usa **los mismos meses y reglas** que A y B (cargó solo enero), que la contraseña vive solo en `.env` y que la instancia **ya no existe** (cobra por hora).""",
        "conceptos_nucleo": [
            {"k": "Idempotency", "nombre": "Idempotencia en la ingesta", "insignia": "🔁 Idempotente"},
            {"k": "Partition pruning", "nombre": "Particionado y poda de particiones", "insignia": "✂️ Poda de particiones"},
            {"k": "Least privilege", "nombre": "Mínimo privilegio en IAM", "insignia": "🛡️ Mínimo privilegio"},
            {"k": "Open table format", "nombre": "Formatos de tabla abiertos (Iceberg)", "insignia": "🧊 Tablas abiertas"},
            {"k": "FinOps", "nombre": "Conciencia de costo (medir y apagar)", "insignia": "💸 Costo medido"},
        ],
        "checklist": [
            {"id": "c1", "item": "Bucket seguro (acceso público bloqueado, cifrado, ciclo de vida)", "verificar": "Consola de S3: *Permissions* (Block public access: On), *Properties* (cifrado), *Management* (reglas).", "rojas": "Bucket público; sin cifrado; sin regla de subidas incompletas.", "pts": 4},
            {"id": "c2", "item": "Ingesta **idempotente con reintentos**", "verificar": "Ejecuta `ingest.py` dos veces en vivo: la segunda omite todo y no cambia `LastModified`. Revisa el código: huella, validación de tamaño, backoff, tratamiento de 403 vs 404.", "rojas": "Clave con fecha de ejecución; sobrescribe siempre; `except: pass`; no valida tamaño; trata 403 como “no existe”.", "pts": 8},
            {"id": "c3", "item": "Política y rol de **mínimo privilegio** + perfil sin llaves", "verificar": "Lee la política: acciones y recursos concretos. Pide `aws s3 ls --profile delab-p01` (listar todo) y verifica que falla. Revisa `~/.aws/config`.", "rojas": "`s3:*`, `Resource: *`, llaves o contraseñas (también la de la base de la opción C) en el código o en el repo; usa el perfil admin para el script.", "pts": 6},
            {"id": "c4", "item": "Estructura **raw** correcta y sin datos transformados", "verificar": "`aws s3 ls --recursive` muestra `raw/tlc_trips/year=2024/month=0X/…`, `raw/taxi_zones/`, `raw/weather/`.", "rojas": "Nombres de carpeta que impiden `MSCK REPAIR`; el clima aplanado en lugar de crudo.", "pts": 4},
            {"id": "c5", "item": "**Tablas raw** con conteos que coinciden con la fuente", "verificar": "Pídele ejecutar el conteo por mes: 2 964 624 · 3 007 526 · 3 582 628 y mostrar cómo comprobó contra el archivo local.", "rojas": "Conteos distintos sin explicación; tipos mal definidos que truncan datos.", "pts": 6},
            {"id": "c6", "item": "**Curated A y B** con la limpieza documentada", "verificar": "`SELECT pickup_month, count(*)` en ambas: 2 872 077 · 2 906 442 · 3 454 820. `docs/reglas.md` explica R1–R4 y qué hizo con las filas eliminadas.", "rojas": "Reglas sin documentar; filas eliminadas sin rastro ni justificación; A y B con conteos distintos.", "pts": 7},
            {"id": "c7", "item": "**Ficha de trade-offs** con mediciones reales", "verificar": "Cada celda tiene un número de *Query stats* propio (no inventado) y la conclusión se apoya en ellos. Compara contra las magnitudes de la clave (±40 %). Si hizo C: sus tiempos son de **los mismos meses y reglas** que A y B (enero), *datos escaneados* dice `n/a` con razón y reporta el **costo por hora**, no “gratis”.", "rojas": "Celdas vacías; números idénticos copiados; sin medir línea base raw; caché de resultados activo; compara C (enero) contra A (tres meses) sin avisar; dice que C es “gratis”.", "pts": 6},
            {"id": "c8", "item": "Tres **respuestas de negocio** correctas (Q1–Q3)", "verificar": "Compara con la clave: totales por mes, 22,51 % / 22,56 % y horas pico (Manhattan 18, 17, 19).", "rojas": "Q2 con promedio de proporciones sin darse cuenta; Q3 sin tratar empates; no filtró tarjeta.", "pts": 5},
            {"id": "c9", "item": "README, diagrama, ADR y commits", "verificar": "Una persona ajena podría reproducirlo con el README. El ADR usa números propios y define cuándo revisaría.", "rojas": "Un solo commit gigante; ADR sin opciones descartadas.", "pts": 2},
            {"id": "c10", "item": "**Teardown** verificado", "verificar": "Pídele mostrar S3, Athena (workgroup), Glue (base) e IAM sin recursos de la misión. Si hizo C: RDS (*Databases* y *Snapshots*) y EC2 → *Security Groups* sin lo suyo, y sin líneas `PG…` en `.env`. Si la reunión es el mismo día, que prometa revisar la factura a las 24 h.", "rojas": "Bucket o workgroup aún existentes; **instancia RDS viva** o snapshot final olvidado; nunca revisó costos.", "pts": 2},
        ],
        "preguntas": [
            {"id": "P1-01", "proyectos": [1], "tipo": "concepto",
             "es": "Cuéntame qué pasa si corres tu ingesta dos veces seguidas, y qué pasa si se corta a la mitad de un archivo de 60 MB.",
             "en": "Tell me what happens if you run your ingestion twice in a row, and what happens if it dies halfway through a 60 MB file.",
             "intencion": "Evalúa **idempotencia** y atomicidad de la ingesta: la segunda corrida no cambia el resultado y un fallo no deja basura visible.",
             "anclas": {1: "Dice que “funciona” o “sobrescribiría”; no distingue duplicar de reemplazar.", 2: "Sabe que no debe duplicar y menciona sobrescribir la misma clave, pero no cómo evita descargar de nuevo ni qué pasa con una subida a medias.", 3: "Explica clave determinística + huella (ETag/tamaño) para omitir, validación de tamaño, y que S3 solo muestra el objeto cuando la subida termina; menciona limpiar subidas incompletas.", 4: "Además razona qué pasa si la fuente republica (cambia la huella), la concurrencia de dos ejecuciones y cómo lo llevaría a un orquestador con reintentos."},
             "errores": ["Confundir idempotencia con “no falla”", "Creer que un archivo cortado queda visible en S3", "Usar la fecha de ejecución en la clave del objeto"],
             "repreguntas": ["¿Y si dos personas lo corren a la vez?", "¿Cómo te enterarías de que la fuente republicó marzo?", "¿Qué cambia si en vez de archivos fueran filas en una tabla?"]},
            {"id": "P1-02", "proyectos": [1], "tipo": "depuracion",
             "es": "Tu script pregunta si un objeto ya existe y recibe un 403 en lugar de un 404. ¿Qué te dice eso y qué haces?",
             "en": "Your script checks whether an object already exists and gets a 403 instead of a 404. What does that tell you and what do you do?",
             "intencion": "Evalúa comprensión de **permisos en S3** (ListBucket determina si se revela la existencia) y el hábito de **no esconder errores**.",
             "anclas": {1: "“Es un error de AWS”; reintentaría.", 2: "Sabe que 403 es de permisos pero no relaciona con `s3:ListBucket`.", 3: "Explica que sin `ListBucket` S3 devuelve 403 para claves inexistentes; distingue 404 de 403; no trata 403 como “no existe”; ajusta la política.", 4: "Además discute el equilibrio entre ocultar existencia y utilidad, lo reproduce con otro perfil y define cómo registrar y alertar el error."},
             "errores": ["Tratar cualquier error como “no existe”", "Dar permisos amplios para “que funcione”"],
             "repreguntas": ["¿Cómo lo probarías con un perfil distinto?", "¿Por qué S3 hace eso a propósito?"]},
            {"id": "P1-03", "proyectos": [1], "tipo": "concepto",
             "es": "Explícame tu política de IAM como si yo fuera nuevo en el equipo. ¿Qué pasaría con `s3:*` sobre todo? ¿Qué no puede hacer tu rol y cómo lo comprobaste?",
             "en": "Explain your IAM policy as if I were new to the team. What would change with s3:* on everything? What can your role not do, and how did you verify it?",
             "intencion": "Evalúa **mínimo privilegio** con evidencia (pruebas negativas), no solo la política copiada.",
             "anclas": {1: "Repite “es para tener permisos”; no puede leerla.", 2: "Entiende acciones y recursos por separado; no sabe qué se pierde al ser más amplia ni lo probó.", 3: "Explica cada declaración (acciones y recursos), por qué ListBucket va en el bucket y los objetos en `raw/*`, y muestra pruebas negativas.", 4: "Además cita condiciones, límites de permisos, separación de roles (ingesta vs consulta) y cómo auditar con CloudTrail/Access Analyzer."},
             "errores": ["Pensar que “mínimo” es “lo que funciona”", "Dar acceso a toda la cuenta para facilitar"],
             "repreguntas": ["¿Quién debería poder borrar el bucket?", "¿Cómo darías acceso de solo lectura a un analista?"]},
            {"id": "P1-04", "proyectos": [1], "tipo": "escenario",
             "es": "¿Cómo supiste que el particionado realmente funcionó? Enséñame un número y explícame por qué cambió.",
             "en": "How did you know the partitioning actually worked? Show me a number and explain why it changed.",
             "intencion": "Evalúa **partition pruning** con medición, no por fe.",
             "anclas": {1: "“Está particionado, así que es más rápido.”", 2: "Menciona que escanea menos pero no tiene números o no sabe leerlos.", 3: "Compara *Data scanned* de M1 y M2 (≈ 1/3) y explica poda por partición + lectura de solo las columnas necesarias; sabe del mínimo de 10 MB.", 4: "Además explica cuándo el particionado perjudica (demasiadas particiones, archivos pequeños), el efecto de filtrar por una columna que no es de partición y la partición oculta de Iceberg."},
             "errores": ["Confundir poda de particiones con poda de columnas", "Filtrar por una función de la columna de partición y perder la poda"],
             "repreguntas": ["¿Qué pasa si filtras con `pickup_ts` en la opción A?", "¿Cuántas particiones es demasiado?"]},
            {"id": "P1-05", "proyectos": [1], "tipo": "concepto",
             "es": "¿Por qué Parquet y no CSV para la capa curated? ¿Qué cambia en costo y velocidad en Athena y por qué?",
             "en": "Why Parquet instead of CSV for the curated layer? What changes in cost and speed in Athena, and why?",
             "intencion": "Verifica comprensión del **almacenamiento columnar** y su efecto en el costo por escaneo.",
             "anclas": {1: "“Parquet es más moderno.”", 2: "Sabe que comprime y es columnar pero no relaciona con bytes escaneados.", 3: "Explica lectura solo de columnas necesarias, compresión, tipos y estadísticas; lo conecta con el costo por TB escaneado y lo muestra con sus números.", 4: "Además discute codificación, tamaño de row groups, estadísticas por columna para saltar bloques y cuándo CSV sigue teniendo sentido (intercambio)."},
             "errores": ["Pensar que Parquet siempre es mejor sin matices"],
             "repreguntas": ["¿Qué columnas leyó tu consulta M1?", "¿Y si fuera `SELECT *`?"]},
            {"id": "P1-06", "proyectos": [1], "tipo": "tradeoff",
             "es": "La TLC republica marzo con correcciones. ¿Cómo lo reemplazas en la tabla de Parquet y cómo en Iceberg? ¿Cuál prefieres en producción y cuándo cambiarías de opinión?",
             "en": "TLC republishes March with corrections. How do you replace it in the Parquet table and in Iceberg? Which would you pick for production and when would you change your mind?",
             "intencion": "Evalúa **trade-offs reales** entre formatos y comprensión de transaccionalidad.",
             "anclas": {1: "“Volvería a cargar todo.”", 2: "Sabe que hay que borrar y volver a cargar pero no el riesgo de hacerlo a medias.", 3: "En A: borrar archivos/partición y reinsertar (pasos manuales, ventana inconsistente); en B: DELETE + INSERT transaccional con snapshots y reversibilidad. Elige con criterio.", 4: "Además contempla consumidores concurrentes, `MERGE`, compactación/`VACUUM`, costo y qué señales le harían cambiar de decisión."},
             "errores": ["Decir “Iceberg es mejor” sin contexto", "Ignorar la ventana en que la tabla queda inconsistente"],
             "repreguntas": ["¿Qué ve un analista que consulta durante el reemplazo?", "¿Cuándo preferirías A?"]},
            {"id": "P1-07", "proyectos": [1], "tipo": "diseno",
             "es": "¿Quién decide que una fila es “mala”? ¿Qué hiciste con las filas fuera de rango y por qué no (o sí) las borraste?",
             "en": "Who decides that a row is “bad”? What did you do with out-of-range rows, and why did you (or didn't you) delete them?",
             "intencion": "Evalúa criterio sobre **calidad de datos**: reglas, auditabilidad y comunicación al negocio.",
             "anclas": {1: "“Las borré porque estaban mal.”", 2: "Documenta las reglas pero no justifica ni las audita.", 3: "Distingue borrar, apartar (cuarentena) y marcar; justifica cada regla con el negocio y deja rastro de lo eliminado.", 4: "Además cuantifica el impacto (≈ 3,4 % de filas eliminadas), propone métricas de calidad a lo largo del tiempo y alerta cuando el porcentaje cambia."},
             "errores": ["Eliminar sin conservar evidencia", "Asumir que los datos públicos son correctos"],
             "repreguntas": ["¿Y si el negocio quiere los viajes de distancia 0?", "¿Cómo te enterarías de que la fuente empeoró?"]},
            {"id": "P1-08", "proyectos": [1], "tipo": "depuracion",
             "es": "Cruzaste viajes con clima por hora. ¿Qué supuestos hace ese cruce y cómo comprobarías que no te engaña?",
             "en": "You joined trips with hourly weather. What assumptions does that join make, and how would you check it isn't misleading you?",
             "intencion": "Evalúa **pensamiento crítico** sobre datos: zonas horarias, granularidad espacial y validación.",
             "anclas": {1: "“Se unen por la hora.”", 2: "Menciona que el clima es de un solo punto pero no revisa los relojes.", 3: "Identifica supuestos (un punto para toda la ciudad, hora local vs UTC, cambio de horario de verano) y propone verificar con una serie en UTC.", 4: "Además lo verificó con datos, cuantificó el impacto y define una convención (guardar UTC, convertir al mostrar)."},
             "errores": ["Confiar en la etiqueta de zona horaria sin comprobarla"],
             "repreguntas": ["¿Qué pasa el 10 de marzo?", "¿Cambia la conclusión de las propinas?"]},
            {"id": "P1-09", "proyectos": [1], "tipo": "escenario",
             "es": "Supón que no son 160 MB sino 10 TB. ¿Qué cambiarías primero de lo que construiste y qué dejarías igual?",
             "en": "Suppose it's 10 TB instead of 160 MB. What would you change first, and what would you keep?",
             "intencion": "Evalúa razonamiento de **escala** sin sobre-ingeniería.",
             "anclas": {1: "“Compraría un servidor más grande.”", 2: "Menciona particionar más o usar Spark sin concretar.", 3: "Identifica cuellos de botella reales (archivos pequeños, tamaño de partición, ingesta paralela, costo de escaneo) y propone cambios proporcionales; conserva formatos abiertos.", 4: "Además razona costos con números (TB × precio), cambia de motor solo cuando hace falta y define cómo validaría el diseño antes de pagar la escala."},
             "errores": ["Reescribir todo en Spark por reflejo", "Ignorar que el costo de Athena escala con los bytes escaneados"],
             "repreguntas": ["¿Qué medirías primero?", "¿A partir de qué volumen cambiarías de motor?"]},
            {"id": "P1-10", "proyectos": [1], "tipo": "tradeoff",
             "es": "¿Cuánto costó realmente tu misión y en qué se fue el costo? ¿Cómo lo verificaste?",
             "en": "How much did your project actually cost and where did the cost go? How did you verify it?",
             "intencion": "Evalúa **FinOps práctico**: atribución del costo y verificación posterior.",
             "anclas": {1: "“Casi nada.”", 2: "Da una cifra pero no sabe de dónde sale ni la comprobó.", 3: "Desglosa por servicio (S3, Athena, solicitudes y, si hizo C, la base RDS por hora), lo respalda con *Cost Explorer* o la factura y reconoce los costos no visibles inmediatamente.", 4: "Además proyecta el costo con más datos, identifica el mayor riesgo de gasto (por ejemplo, una instancia RDS olvidada) y define controles preventivos."},
             "errores": ["Confiar solo en el crédito sin mirar el costo bruto", "Olvidar que RDS cobra por hora aunque nadie consulte"],
             "repreguntas": ["¿Qué te costó el DROP/DELETE olvidado?", "¿Cómo asignarías este costo a un proyecto?", "¿Cuánto costaría tu base RDS si se queda encendida un mes?"]},
            {"id": "P1-11", "proyectos": [1], "tipo": "conducta",
             "es": "¿Cómo sabes que no queda nada cobrando? Enséñamelo.",
             "en": "How do you know nothing is left running that could incur charges? Show me.",
             "intencion": "Mide **disciplina operativa** de teardown con verificación.",
             "anclas": {1: "“Lo borré todo.”", 2: "Borró lo principal pero no revisó rastros (workgroups, logs, otras regiones).", 3: "Recorre S3, Athena, Glue e IAM (y RDS: instancias, snapshots y security groups, si hizo C); verifica la factura al día siguiente.", 4: "Además automatiza un chequeo (script o etiquetas) y propone presupuestos o alarmas por etiqueta."},
             "errores": ["Olvidar buckets de resultados de Athena", "No mirar otra región", "Borrar la instancia RDS pero dejar el snapshot final o el security group"],
             "repreguntas": ["¿Y los recursos que creaste desde la consola sin etiqueta?"]},
            {"id": "P1-12", "proyectos": [1], "tipo": "concepto",
             "es": "En tu consulta de horas pico usaste una función de ventana. ¿Qué pasa con los empates y cuál usarías (`row_number`, `rank` o `dense_rank`)?",
             "en": "In your peak-hours query you used a window function. What happens with ties, and which would you use (row_number, rank or dense_rank)?",
             "intencion": "Evalúa **SQL de ventana** y criterio de resultados deterministas.",
             "anclas": {1: "Usa una sin saber por qué.", 2: "Conoce las tres pero no sabe cuándo difieren.", 3: "Explica la diferencia con un empate real de sus datos (EWR/Staten Island) y elige según lo que el negocio pide; sabe que `row_number` no es determinista sin desempate.", 4: "Además añade desempate explícito, comenta el costo de ordenar particiones grandes y propone una vista estable."},
             "errores": ["Pensar que `row_number` “siempre” devuelve lo mismo"],
             "repreguntas": ["¿Cuántas filas devolvería cada una?", "¿Cómo harías el resultado estable?"]},
            {"id": "P1-13", "proyectos": [1], "tipo": "tradeoff",
             "es": "Si hiciste la opción C, ¿por qué no usarías PostgreSQL en RDS para guardar 10 TB de viajes? ¿Y cuándo sí la elegirías en lugar de Athena?",
             "en": "If you did option C, why wouldn't you use PostgreSQL on RDS to store 10 TB of trips? And when would you pick it over Athena?",
             "intencion": "Evalúa el contraste **base relacional vs lago**: modelo de costo (por hora encendida vs por bytes escaneados), almacenamiento por filas vs columnar, escala y tipo de carga (OLTP vs OLAP).",
             "anclas": {1: "“PostgreSQL es más lento” sin razones, o “es gratis”.", 2: "Sabe que no escala igual y que cobra por hora, pero no lo relaciona con filas vs columnas ni con el tipo de carga.", 3: "Explica cobro por hora vs por escaneo; lectura de filas completas (*Seq Scan*) vs columnar; el límite de una máquina; y elige PostgreSQL para consultas puntuales, datos que cambian fila a fila o equipos que ya lo operan. Lo respalda con sus tiempos y su `EXPLAIN`.", 4: "Además razona esquemas mixtos (PostgreSQL para el servicio operacional y copia analítica en el lago), alternativas de almacén columnar, particionado e índices, y qué mediría con volúmenes mayores antes de decidir."},
             "errores": ["Decir que RDS “es gratis si no lo uso”", "Creer que un índice acelera cualquier consulta analítica"],
             "repreguntas": ["¿Qué mostró tu `EXPLAIN` analítico y por qué el índice no ayudó?", "¿Cuánto costaría tu instancia encendida un mes?", "¿Qué pasaría con 50 analistas consultando a la vez?"]},
            {"id": "P1-14", "proyectos": [1], "tipo": "diseno",
             "es": "Tu base de datos tenía acceso público. ¿Qué la protegía y qué cambiarías para producción?",
             "en": "Your database was publicly accessible. What protected it, and what would you change for production?",
             "intencion": "Evalúa **seguridad de red y de credenciales** al conectar una base en la nube: security group, exposición pública, cifrado en tránsito y manejo de contraseñas.",
             "anclas": {1: "“Tenía contraseña” o “no pasa nada porque es de prueba”.", 2: "Sabe que el security group limita quién entra, pero no distingue puerto, origen ni el riesgo de `0.0.0.0/0`.", 3: "Explica la regla (puerto 5432 solo desde su IP), que la IP cambia, la contraseña solo en `.env` (nunca en el código ni en Git) y `sslmode=require`; y en producción: subred privada, acceso por VPN o bastión, y un gestor de secretos.", 4: "Además menciona usuarios de aplicación con mínimo privilegio (no el administrador), rotación de credenciales, autenticación con IAM, auditoría y el costo o latencia de cada alternativa."},
             "errores": ["Abrir `0.0.0.0/0` “para que funcione”", "Dejar la contraseña en el código o en el historial de Git"],
             "repreguntas": ["¿Qué pasa si tu IP cambia?", "¿Cómo darías acceso a otro compañero sin compartir la contraseña?"]},
        ],
        "cartas": [
            {"titulo": "Mes republicado", "giro": "La TLC republica marzo con correcciones de tarifas.", "pregunta": "¿Cómo se entera tu pipeline y cómo actualizas curated sin duplicar ni dejar a nadie con números a medias?", "buscar": "Huella/ETag, reemplazo por partición o DELETE+INSERT, versiones/time travel, comunicación a consumidores."},
            {"titulo": "Columna nueva", "giro": "El proveedor añade una columna `fee_nueva` a los archivos desde abril.", "pregunta": "¿Qué pasa hoy con tus tablas? ¿Cómo lo detectas antes que un analista?", "buscar": "Esquema por nombre, evolución en Iceberg, validación de esquema en ingesta, contrato de datos."},
            {"titulo": "Athena − 80 %", "giro": "Te piden recortar el costo de Athena un 80 % sin perder resultados.", "pregunta": "¿Dónde buscas primero y cómo lo demuestras?", "buscar": "Medir primero; columnas, poda, compresión, tabla curada, caché de resultados; no tocar calidad."},
            {"titulo": "Casi tiempo real", "giro": "Quieren ver los viajes del día con menos de 5 minutos de retraso.", "pregunta": "¿Qué cambia en tu diseño y qué costo trae?", "buscar": "Preguntar si de verdad hace falta; micro-batch vs streaming; ingesta continua; costo permanente."},
            {"titulo": "Otra cuenta quiere consultar", "giro": "Otra cuenta de AWS necesita consultar tu tabla curada.", "pregunta": "¿Cómo le das acceso sin copiar datos ni compartir credenciales?", "buscar": "Roles entre cuentas, políticas de bucket, catálogo compartido, Lake Formation (concepto)."},
            {"titulo": "Dos dashboards, dos lluvias", "giro": "Dos dashboards muestran lluvia en horas distintas del 15 de marzo.", "pregunta": "¿Cómo lo investigas y qué convención propones?", "buscar": "Zonas horarias, UTC como estándar, horario de verano, verificación con otra serie."},
            {"titulo": "La base que nadie apagó", "giro": "Un compañero dejó una instancia RDS encendida durante un mes y nadie la consultó.", "pregunta": "¿Qué factura esperas, cómo lo detectas antes y qué cambias para que no se repita?", "buscar": "≈ 0,02–0,03 USD/h × 730 h ≈ 15–20 USD (aproximado); presupuestos y alertas por etiqueta; teardown el mismo día; automatizar la limpieza; cobro por hora encendida vs por bytes escaneados."},
        ],
        "clave": [
            {"titulo": "Cifras de la fuente (verificadas el 2026-12-14)", "md": """- **Tamaños:** enero 49 961 641 B · febrero 50 349 284 B · marzo 60 078 280 B · zonas 12 331 B · clima ≈ 62 KB (2 184 horas, 91 días × 24).
- **Filas:** 2 964 624 · 3 007 526 · 3 582 628 (suma **9 554 778**).
- **R1 fuera de mes:** 18 · 15 · 23. **R2 bajada < subida:** 56 · 7 · 117. **R3 total < 0:** 35 504 · 36 080 · 44 311. **R4 distancia ≤ 0:** 60 371 · 68 225 · 87 168.
- **Filas limpias:** 2 872 077 · 2 906 442 · 3 454 820 (suma **9 233 339**; se eliminan 321 439 = 3,4 %).
- **Suma de `total_amount` (limpio):** 78 486 550,10 · 79 050 628,33 · 95 891 176,82.
- **Propina total (limpio):** 9 763 252,88 · 9 814 673,46 · 11 297 442,43.
- **Hallazgos extra:** fechas absurdas (2002‑12‑31, 2008‑12‑31) en archivos de 2024; `passenger_count` nulo en 140 162 · 185 610 · 426 190 filas; columna `Airport_fee` con A mayúscula; zonas con valores literales `Unknown` (264) y `N/A` (265)."""},
            {"titulo": "Q1 · ingresos por borough y mes (limpio)", "md": """- Bronx: 208 398,87 · 213 535,39 · 328 420,99
- Brooklyn: 740 123,11 · 807 834,79 · 1 286 654,70
- EWR: 4 860,04 · 5 319,94 · 7 540,96
- **Manhattan:** 58 583 728,87 · 60 599 924,91 · 72 282 322,03
- N/A: 57 586,14 · 43 092,26 · 63 868,90
- **Queens:** 18 625 369,72 · 17 125 910,70 · 21 610 100,80
- Staten Island: 2 822,95 · 2 390,08 · 3 669,56
- Unknown: 263 660,40 · 252 620,26 · 308 598,88

Manhattan concentra ≈ 90 % de los viajes; Queens es alto por los aeropuertos."""},
            {"titulo": "Q2 · propina y lluvia (cruce tal como lo sirve la API)", "md": """- Viajes con tarjeta y `fare_amount > 0`: **7 196 391** (77,9 % de los limpios).
- **Sin lluvia:** 5 914 148 viajes · **22,51 %**. **Con lluvia:** 1 282 243 viajes · **22,56 %** → diferencia ≈ 0,04 puntos: **no hay efecto apreciable**.
- **Promedio simple** de proporciones por viaje: 25,42 % sin lluvia y 26,38 % con lluvia (distinto y engañoso: pesa igual un viaje de 3 USD que uno de 80 USD).
- 1 681 303 viajes limpios (18,2 %) caen en horas con lluvia."""},
            {"titulo": "Q3 · top‑3 horas por viajes y borough (`rank`)", "md": """- Manhattan: 18 h (612 674), 17 h (578 170), 19 h (534 010)
- Queens: 16 h (55 974), 19 h (53 787), 15 h (52 779)
- Brooklyn: 8 h (6 255), 7 h (5 671), 9 h (5 420)
- Bronx: 7 h (2 098), 8 h (1 923), 9 h (1 660)
- Unknown: 18 h (1 963), 17 h (1 923), 15 h (1 801) · N/A: 16 h (152), 15 h (136), 17 h (134)
- **EWR (empate):** 16 h (27), 15 h (19) y 18 h (19). **Staten Island (empate):** 15 h (15), 13 h (14), y **4 h y 23 h con 12**.
- Filas del resultado: `row_number` → 24; `rank` → **25**; `dense_rank` → 26."""},
            {"titulo": "Reto del reloj (medido el 2026-12-14)", "md": """Con `timezone=America/New_York` la respuesta trae `utc_offset_seconds = -18000` (UTC−5) para **todo** el rango. Comparada con la serie en UTC:

- 1 de enero a 9 de marzo: coincide con UTC−5 (1 632 de 1 632 horas).
- 11 al 31 de marzo: coincide con UTC−5 en **504 de 504 horas** y con el desfase real del horario de verano (UTC−4) solo en 15 de 504.
- Consecuencia: durante el horario de verano, las etiquetas del JSON van **una hora atrás** de la hora local real. **151 194 viajes** (1,6 % del total; 4,4 % de marzo) quedan con la bandera de lluvia equivocada.
- La conclusión de propinas no cambia (con el cruce corregido: **22,52 %** sin lluvia vs **22,55 %** con lluvia), pero cualquier métrica por hora de marzo sí se desalinea.
- Solución: pedir `timezone=UTC` y convertir con `AT TIME ZONE 'America/New_York'`. Comportamiento medido en la fecha indicada: la API puede cambiar; lo que importa es que el estudiante **verifique con datos**."""},
            {"titulo": "Magnitudes de datos escaneados (calculadas, NO medidas en Athena)", "md": """Calculadas con los metadatos de los Parquet (bytes comprimidos por columna). Úsalas como orden de magnitud (±40 %):

- **Raw:** M1 (3 meses, 5 columnas: dos timestamps, distancia, zona, total) ≈ **119 MB**; M2 (solo marzo) ≈ **45 MB**; `SELECT *` 3 meses ≈ **160 MB**.
- **Curated (A o B):** M1 ≈ **22 MB**; M2 (solo marzo) ≈ **8 MB** → se factura el **mínimo de 10 MB**; M3 ≈ **47 MB**.
- Lectura: la tabla curada **ya aplicó las reglas**, así que las consultas no necesitan leer las columnas de validación → ≈ 5× menos que raw. La poda por mes baja M2 a ≈ 1/3.
- Costo de lista: 160 MB ≈ 0,0008 USD. Todo el proyecto cuesta centavos; lo importante es el hábito."""},
            {"titulo": "Opción C · PostgreSQL en RDS (cifras verificadas y rangos ORIENTATIVOS)", "md": """**Cifras que sí están verificadas** (salen de los mismos Parquet de enero):
- `raw_trips` (enero): **2 964 624** filas · `zones`: **265** · `curated_trips` con R1–R4: **2 872 077**.
- **Q1 de enero** (suma de `total_amount`): Bronx 208 398,87 · Brooklyn 740 123,11 · EWR 4 860,04 · **Manhattan 58 583 728,87** · N/A 57 586,14 · **Queens 18 625 369,72** · Staten Island 2 822,95 · Unknown 263 660,40 (total **78 486 550,10**).
- **Q3:** esta clave no trae cifras de solo enero. Debe **coincidir con la opción A** filtrando `pickup_month = '2024-01'` (con `rank()`, empates incluidos).

**Rangos ORIENTATIVOS · NO medidos** (estimaciones razonadas para `db.t4g.micro` con 20 GiB; el tiempo real depende de la velocidad de subida del estudiante y de la caché. Úsalos solo para detectar valores absurdos, **no para puntuar**):
- Carga de enero con `pg_load.py` (Python + COPY): ≈ 1–5 min. Tres meses: ≈ 3 veces más.
- `CREATE TABLE … AS` de la capa curated: ≈ 10–60 s. `CREATE INDEX` sobre `pickup_ts`: ≈ 5–30 s.
- Q1 y Q3 (≈ 2,9 M de filas): ≈ 2–15 s, más lenta la primera vez (caché frío).
- Consulta selectiva (una hora de un día): sin índice ≈ 0,5–3 s con *Seq Scan*; con índice, del orden de decenas de milisegundos con *Index Scan* o *Bitmap Scan*. El `EXPLAIN` de Q1 sigue en *Seq Scan*.
- Costo (precios de lista aproximados, **confírmalos**): instancia ≈ 0,016 USD/h + disco de 20 GiB ≈ 0,003 USD/h + IPv4 pública ≈ 0,005 USD/h → ≈ 0,02–0,03 USD/h. **Un mes encendida ≈ 15–20 USD**; una sesión de 3–4 h ≈ 0,1 USD.
- Lectura: PostgreSQL no cobra por bytes escaneados sino por **tiempo encendido**; por eso `n/a` en *datos escaneados* es correcto y la celda importante es el costo por hora."""},
            {"titulo": "Trampas conocidas de esta misión", "md": """- **CTAS con `external_location`** falla si el workgroup obliga la ubicación de resultados (*override*); y no se puede repetir si el destino no está vacío.
- **403 vs 404** en `head_object` sin `s3:ListBucket`.
- `MSCK REPAIR` no encuentra nada si las carpetas no son `clave=valor`; y `month` debe ser **string** para conservar el cero.
- **`HIVE_BAD_DATA`** si el tipo de la tabla no coincide con el tipo físico del Parquet.
- `OpenCSVSerDe` lo trae todo como texto y la zona 265 tiene el borough literal `N/A` (¡pandas lo convierte en nulo!).
- Con *Reuse query results* activo, la segunda corrida escanea 0 bytes y la comparación no vale.
- Cancelar una consulta **también cobra** lo escaneado hasta ese momento.
- **Opción C:** `round(double precision, 2)` no existe en PostgreSQL (usa `numeric` o `::numeric`) y `hour()` tampoco (`extract(hour FROM ts)`). Si la base no responde: *Public access* en No, regla del *security group* con otra IP o VPN, host mal copiado o falta `PGSSLMODE=require`. La contraseña maestra de RDS no admite algunos caracteres (`/`, `@`, comillas). Recargar sin `DELETE` duplica filas; con `DELETE` quedan filas muertas hasta el *autovacuum* (es normal). El security group no se puede borrar mientras exista la instancia, y un *final snapshot* olvidado se factura."""},
        ],
        "soluciones": [
            {"titulo": "Ingesta idempotente", "d": "- Huella por ETag como metadato del objeto (referencia).\n- `head_object` + comparación de tamaño: válido, más débil si cambia el contenido con igual tamaño.\n- `aws s3 sync` desde un script: válido y simple, con menos control de errores.\n- Lambda programada: válido pero excesivo para esta escala."},
            {"titulo": "Formato curated", "d": "- **A** si el equipo ya opera con carpetas Hive y la carga es solo *append*.\n- **B** para equipos que corrigen o reemplazan datos con frecuencia, o con varios consumidores.\n- **C (PostgreSQL en RDS)** para datos que cambian fila a fila, consultas puntuales con índices o equipos que ya operan PostgreSQL; no para escaneos analíticos masivos ni volúmenes que crecen sin límite. Exige justificar el costo por hora."},
            {"titulo": "Carga a PostgreSQL", "d": "- **COPY** con `psycopg` desde el Parquet (referencia): rápido y simple.\n- `INSERT` por lotes (`executemany`): válido, más lento.\n- `\\copy` de `psql` sobre un CSV exportado: válido (exige instalar `psql`).\n- Pandas `to_sql`: válido con volúmenes pequeños; mal ejemplo para millones de filas.\n- **No es válido:** la contraseña en el código, o una carga que no sea idempotente."},
            {"titulo": "Limpieza", "d": "- Borrar, apartar a una tabla de cuarentena o marcar con una bandera: todos válidos **si hay justificación y rastro**.\n- Lo mejor para auditoría: cuarentena + métrica de porcentaje descartado."},
            {"titulo": "Clima", "d": "- **ELT** (crudo en raw y UNNEST en SQL): referencia.\n- **ETL** (aplanar en Python): válido, pero conserva el original."},
        ],
        "referencia": [
            {"archivo": "ingest.py", "lang": "python", "code": ref("ingest.py")},
            {"archivo": "policy.json", "lang": "json", "code": POLICY},
            {"archivo": "sql/01_raw_trips.sql", "lang": "sql", "code": ref("sql/01_raw_trips.sql")},
            {"archivo": "sql/02_raw_zones_weather.sql", "lang": "sql", "code": ref("sql/02_raw_zones_weather.sql")},
            {"archivo": "sql/03_checks_raw.sql", "lang": "sql", "code": ref("sql/03_checks_raw.sql")},
            {"archivo": "sql/05_ctas_parquet.sql", "lang": "sql", "code": ref("sql/05_ctas_parquet.sql")},
            {"archivo": "sql/06_ctas_iceberg.sql", "lang": "sql", "code": ref("sql/06_ctas_iceberg.sql")},
            {"archivo": "sql/08_iceberg_ops.sql", "lang": "sql", "code": ref("sql/08_iceberg_ops.sql")},
            {"archivo": "sql/09_measure.sql", "lang": "sql", "code": ref("sql/09_measure.sql")},
            {"archivo": "sql/10_business_q2.sql", "lang": "sql", "code": ref("sql/10_business_q2.sql")},
            {"archivo": "pg_load.py", "lang": "python", "code": ref("pg_load.py")},
            {"archivo": "pg_query.py", "lang": "python", "code": ref("pg_query.py")},
            {"archivo": "sql/11_pg_curated.sql", "lang": "sql", "code": ref("sql/11_pg_curated.sql")},
            {"archivo": "sql/12_pg_queries.sql", "lang": "sql", "code": ref("sql/12_pg_queries.sql")},
            {"archivo": "sql/13_pg_plan.sql", "lang": "sql", "code": ref("sql/13_pg_plan.sql")},
        ],
        "pistas": [
            "Empieza con: “cuéntame qué pasa si corres `ingest.py` otra vez”. Si no lo ejecutó dos veces, pídele hacerlo **en vivo**.",
            "Pide ver la política IAM y busca comodines. Luego: “¿qué no puede hacer tu rol?”",
            "Pídele los números de *Data scanned* de su consola y compáralos con las magnitudes de la clave (±40 %). Si son idénticos entre opciones, probablemente no los midió.",
            "No aceptes “Iceberg es mejor”: pide **una situación donde A o C ganen**.",
            "Para el teardown, pide ver S3, Athena (workgroups), Glue (bases) e IAM **vacíos** de recursos de la misión. Si hizo C, añade RDS (*Databases* y *Snapshots*) y EC2 → *Security Groups*.",
            "Si hizo C: pide su regla de entrada del *security group* (solo su IP, **no** `0.0.0.0/0`), que `.env` esté en `.gitignore` y que no haya contraseñas en el repositorio. Pregúntale por qué en C no le salen bytes escaneados y cuánto costaría dejar la base un mes.",
            "Carta recomendada para cerrar: **Mes republicado** (une idempotencia, formatos y comunicación). Si hizo C: **La base que nadie apagó**.",
        ],
    },
}
