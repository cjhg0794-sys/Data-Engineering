# -*- coding: utf-8 -*-
"""Misión 02 · Snowflake: del lake al modelo estrella."""
from pathlib import Path

REF = Path(__file__).resolve().parent.parent / "referencia" / "p02"


def ref(rel):
    return (REF / rel).read_text(encoding="utf-8").rstrip("\n")


POLICY = ref("policy_snowflake_read.json")
TRUST = ref("trust_policy.json")
SEED = ref("seed_sin_m01.sh")
SQL_WH = ref("sql/01_warehouse_monitor.sql")
SQL_INT = ref("sql/02a_integration.sql")
SQL_STAGE = ref("sql/02b_stage.sql")
SQL_INFER = ref("sql/03a_infer_schema.sql")
SQL_RAW_DDL = ref("sql/03b_create_raw_trips.sql")
SQL_COPY = ref("sql/03c_copy_trips.sql")                 # solución (solo evaluador)
SQL_COPY_SKEL = ref("sql/03c_copy_trips_skeleton.sql")
SQL_CHECKS = ref("sql/03d_checks.sql")
SQL_ZONES = ref("sql/04a_zones.sql")
SQL_WEATHER = ref("sql/04b_weather.sql")
SQL_FLATTEN = ref("sql/04c_flatten.sql")                 # solución (solo evaluador)
SQL_ERR = ref("sql/05_copy_errors.sql")
SQL_DIMS_GIVEN = ref("sql/06a_dims_given.sql")
SQL_DIMS_SKEL = ref("sql/06_dims_skeleton.sql")
SQL_DIMS = ref("sql/06_dims.sql")                        # solución (solo evaluador)
SQL_DIMS_CHECK = ref("sql/06b_dims_check.sql")
SQL_FACT_SKEL = ref("sql/07_fact_skeleton.sql")
SQL_FACT = ref("sql/07_fact.sql")                        # solución (solo evaluador)
SQL_REJ = ref("sql/07b_rejected_checks.sql")
SQL_BIZ_SKEL = ref("sql/08_business_skeleton.sql")
SQL_BIZ = ref("sql/08_business.sql")                     # solución (solo evaluador)
SQL_MEASURE = ref("sql/09_measure.sql")
SQL_TASK = ref("sql/10_task.sql")
SQL_PIPE = ref("sql/11_snowpipe.sql")
SQL_ICE = ref("sql/12_iceberg_sketch.sql")
SQL_TEAR = ref("sql/13_teardown.sql")

# ---------------------------------------------------------------------------- pistas (3 niveles)
H_COPY_NAMES = r'''**TODO 1.** `INFER_SCHEMA` te mostró los nombres reales de las columnas. Cópialos **tal cual**: `$1:NOMBRE` distingue mayúsculas de minúsculas y, si lo escribes mal, **no da error: da NULL en todas las filas**.''', \
    r'''Las dos horas empiezan con `tpep_` (todo en minúsculas). La zona de subida lleva mayúsculas en medio: *PU* de *pickup* y una *L* de *Location*.''', \
    r'''```sql snowflake
$1:tpep_pickup_datetime::TIMESTAMP_NTZ
$1:tpep_dropoff_datetime::TIMESTAMP_NTZ
$1:PULocationID::INTEGER
```'''

H_COPY_META = r'''**TODO 2.** Cuando lees desde un stage, Snowflake te ofrece columnas especiales de **metadatos** del archivo. Una trae su ruta y se escribe con el prefijo `METADATA$`.''', \
    r'''No lleva comillas ni `$1:`: es una columna del propio stage. El nombre es la palabra inglesa para «nombre de archivo», todo junto.''', \
    r'''```sql snowflake
METADATA$FILENAME,
```'''

H_COPY_MONTH = r'''**TODO 3.** La ruta del archivo contiene `year=2024/month=01/…`. `REGEXP_SUBSTR` con el parámetro `'e'` extrae lo que queda **dentro de los paréntesis** del patrón. Mira cómo está escrito el patrón del año, justo encima, y haz lo análogo para el mes.''', \
    r'''El año es `year=([0-9]{4})`: cuatro dígitos. El mes tiene **dos**.''', \
    r'''```sql snowflake
'month=([0-9]{2})'
```'''

H_FLATTEN = r'''El JSON del clima trae **tres listas paralelas** (`time`, `temperature_2m` y `precipitation`) con 2184 elementos cada una. `LATERAL FLATTEN(input => w.v:hourly:time) t` produce **una fila por hora** y te da `t.value` (la hora, como texto) y `t.index` (su posición: 0, 1, 2…).''', \
    r'''Para la temperatura de **esa misma hora**, toma la **misma posición** en la otra lista: `GET(w.v:hourly:temperature_2m, t.index)`, y conviértela con `::FLOAT`. Haz lo mismo con `precipitation`.''', \
    r'''La hora viene como `2024-01-01T00:00`. Cambia la `T` por un espacio y conviértela:

```sql snowflake
TO_TIMESTAMP_NTZ(REPLACE(t.value::STRING, 'T', ' '), 'YYYY-MM-DD HH24:MI') AS hour_ts
```'''

H_DIMDATE = r'''`GENERATOR(ROWCOUNT => n)` inventa `n` filas. `ROW_NUMBER() OVER (ORDER BY SEQ4())` las numera 1, 2, 3…; réstale 1 para empezar en 0 y súmalo al primer día con `DATEADD(day, …)`.''', \
    r'''Enero tiene 31 días, febrero de 2024 tiene 29 (año bisiesto) y marzo 31: ¿cuántos suman? El formato de año-mes se escribe `YYYY-MM`.''', \
    r'''```sql snowflake
DATE '2024-01-01'
ROWCOUNT => 91
TO_CHAR(d, 'YYYY-MM')
```'''

H_DIMHOUR = r'''**TODO 4.** Reutiliza tu `SELECT` con `FLATTEN` de la misión anterior dentro de `WITH horas AS ( … )`. Debe devolver exactamente tres columnas: `hour_ts`, `temp_c` y `precip_mm`.''', \
    r'''**TODO 5.** «Llueve» significa que cayó **algo** de agua: cero milímetros no es lluvia, así que la comparación es estricta (¿mayor que?).''', \
    r'''```sql snowflake
COALESCE(precip_mm, 0) > 0 AS is_raining
```'''

H_FACT = r'''**TODO 1.** `dim_hour` está en la hora en que el viaje **empezó**: truncas la hora de la subida, no la de la bajada. **TODO 2.** Los códigos de pago válidos van de 0 a 6; todo lo demás cae en la fila «Sin clasificar».''', \
    r'''**TODO 3.** R1 compara la subida contra el primer día del mes **siguiente**: suma **un** mes. **TODO 4–6.** R2: «la bajada **no es anterior** a la subida». R3: «el total no es negativo». R4: «la distancia es positiva».''', \
    r'''```sql snowflake
DATE_TRUNC('hour', pickup_ts)
CASE WHEN payment_type BETWEEN 0 AND 6 THEN payment_type ELSE -1 END
DATEADD(month, 1, source_month)
dropoff_ts >= pickup_ts   -- R2
total_amount >= 0         -- R3
trip_distance > 0         -- R4
```'''

H_BIZ_Q2 = r'''**Q2.** Tres piezas: la **bandera de lluvia** vive en `dim_hour`; la propina total y la tarifa total son columnas del **hecho**; y «tarjeta de crédito» es una fila de `dim_payment`.''', \
    r'''La propina **ponderada** es la suma de propinas dividida por la suma de tarifas (no el promedio de las proporciones de cada viaje). Revisa la fila de «Tarjeta de crédito» en `dim_payment` para el código.''', \
    r'''```sql snowflake
SELECT h.is_raining AS llueve, COUNT(*) AS viajes,
       ROUND(100.0 * SUM(f.tip_amount) / SUM(f.fare_amount), 2) AS propina_pct
```'''

H_BIZ_Q3 = r'''**Q3.** Quieres un **ranking dentro de cada borough**, ordenado por viajes de mayor a menor. Eso es una función de ventana con `PARTITION BY`.''', \
    r'''Prueba `ROW_NUMBER()`, `RANK()` y `DENSE_RANK()` y **cuenta cuántas filas devuelve cada una**: no son iguales cuando hay empates.''', \
    r'''```sql snowflake
RANK() OVER (PARTITION BY borough ORDER BY viajes DESC) AS rk
```'''

H_INT = r'''Lee el mensaje de error completo. Si empieza con *Error assuming AWS_ROLE*, el problema está en la **política de confianza** del rol (la que pegaste en AWS), no en Snowflake.''', \
    r'''Compara **letra por letra** el `STORAGE_AWS_EXTERNAL_ID` y el `STORAGE_AWS_IAM_USER_ARN` de `DESC INTEGRATION` con lo que pegaste. Un espacio al final o una comilla de más rompen todo. También comprueba que el ARN del rol en la integración sea el de **tu** rol.''', \
    r'''Si cambiaste el rol o el bucket, ajusta la integración y vuelve a leer los valores (pueden cambiar):

```sql snowflake
ALTER STORAGE INTEGRATION DELAB_P02_S3 SET STORAGE_AWS_ROLE_ARN = 'arn:aws:iam::TU_CUENTA:role/delab-p02-snowflake-role';
DESC INTEGRATION DELAB_P02_S3;
```
Después de editar la política de confianza en AWS, espera unos 10–30 segundos y repite `LIST @S3_RAW;`.'''

ADR = r'''# ADR-002 · Cómo carga datos mi pipeline
- **Estado:** aceptada · **Fecha:** AAAA-MM-DD

## Contexto
(Qué llega a S3, con qué frecuencia, quién consulta en Snowflake y cuánto tarda en servir "tarde" un dato.)

## Opciones consideradas
- **A · COPY INTO programado (batch).** …
- **B · Snowpipe (carga continua por eventos).** …
- **C · Tabla Iceberg externa sin mover datos.** …

## Decisión
Elijo **X** porque …  (usa tus números: latencia, créditos de la carga, piezas que mantienes)

## Consecuencias
- (+) …
- (−) …

## Cuándo la revisaría
Cambiaría a **Y** si …  (frecuencia de llegada, volumen, quién más necesita leer los datos)'''

PROYECTO = {
    "id": "p02",
    "estudiante": {
        "meta": {
            "verificado": "2026-12-15 (redactada sin ejecutar: confirma versiones, precios y pantallas de Snowsight)",
            "versiones": [
                ["Datos", "Los mismos de la Misión 01: viajes Yellow Taxi de enero a marzo de 2024 (Parquet), catálogo de zonas (CSV) y clima por hora (JSON)"],
                ["Snowflake", "Cuenta de prueba, edición Enterprise, nube AWS, interfaz web *Snowsight* (hojas de trabajo SQL). Los menús y nombres cambian con frecuencia: busca el equivalente"],
                ["Warehouse", "Tamaño XSMALL = 1 crédito por hora encendido; SMALL = 2; MEDIUM = 4; LARGE = 8 (documentado). Se factura por segundo, con un mínimo de 60 s cada vez que se enciende (confírmalo en la documentación)"],
                ["AWS", "us-east-1 (N. Virginia) · CLI v2 con el perfil SSO `admin` · un rol de IAM que Snowflake asume, sin llaves"],
                ["Python / uv", "Solo para repetir la ingesta de la Misión 01 (`requests`, `boto3`)"],
                ["Costo de la misión", "≈ 1–3 créditos de tu prueba (aproximado) y centavos de S3. Precios y créditos: confírmalos en las páginas oficiales de Snowflake"],
            ],
        },
        "ticket": {
            "de": "Marta Vega · Analítica de negocio, Taxi City",
            "texto": """Movilidad me enseñó su lago de datos: bonito, pero mi equipo no lee Parquet. Queremos hacer **dashboards** y contestar «¿cuánto ingreso por zona y por mes?» sin escribir rutas de S3.

Llévanos los datos de taxis a un **almacén de datos** con un **modelo estrella** que una persona de negocio entienda. Sin llaves de AWS pegadas en ningún lado, con un tope de gasto, y **sin que se quede nada encendido**.""",
        },
        "aprender": [
            "Dar acceso a S3 **sin llaves**: una [[Storage integration|storage integration]], un rol de IAM y un *external ID*",
            "Cargar con `COPY INTO`: leer su historial y sus errores, y por qué cargar dos veces el mismo archivo no duplica",
            "[[Semi-structured data|JSON]] en una columna `VARIANT` y `FLATTEN` para convertirlo en filas",
            "[[Data warehouse|Almacén de datos]] y [[Star schema|modelo estrella]]: declarar el [[Grain|grano]], los hechos y las dimensiones",
            "[[Virtual warehouse|Warehouses]]: tamaño, [[Auto-suspend|auto-suspend]] y [[Resource monitor|resource monitor]] para no quemar créditos",
            "Tres formas de cargar: `COPY INTO` programado, [[Snowpipe]] y Iceberg externo",
        ],
        "practicar": [
            "Escribir SQL de modelado en [[Snowflake]]: `JOIN`, `CTAS` y llaves de dimensiones",
            "Cargar con `COPY INTO` y **leer sus mensajes de error**",
            "Cambiar el tamaño del warehouse y **medir los créditos** que consume",
            "Consultar JSON con `VARIANT` y `FLATTEN`",
        ],
        "radar": ["Snowflake", "Virtual warehouse", "Storage integration", "Star schema", "Fact table", "Dimension table", "Grain", "Semi-structured data", "Resource monitor", "Data warehouse", "Auto-suspend", "Snowpipe"],
        "arquitectura": {
            "title": "Arquitectura de Taxi City en Snowflake",
            "nodes": [
                {"id": "s3", "label": "S3 · raw/", "sub": "Parquet · CSV · JSON", "kind": "store", "col": 0, "row": 1},
                {"id": "iam", "label": "Rol IAM", "sub": "solo lee raw/", "kind": "sec", "col": 0, "row": 2},
                {"id": "int", "label": "Storage integration", "sub": "sin llaves", "kind": "sec", "col": 1, "row": 2},
                {"id": "stg", "label": "Stage externo", "sub": "atajo a la carpeta", "kind": "proc", "col": 1, "row": 1},
                {"id": "wh", "label": "Warehouse XS", "sub": "auto-suspend 60 s", "kind": "proc", "col": 2, "row": 0},
                {"id": "copy", "label": "COPY INTO", "sub": "carga + trazabilidad", "kind": "proc", "col": 2, "row": 1},
                {"id": "rm", "label": "Resource monitor", "sub": "tope de créditos", "kind": "ops", "col": 3, "row": 0},
                {"id": "raw", "label": "Esquema RAW", "sub": "viajes · zonas · clima VARIANT", "kind": "store", "col": 3, "row": 1},
                {"id": "core", "label": "Esquema CORE", "sub": "hechos + 4 dimensiones", "kind": "serve", "col": 4, "row": 1},
            ],
            "edges": [["s3", "stg", "lee"], ["iam", "int", "confía"], ["int", "stg", "credencial temporal"], ["stg", "copy"], ["wh", "copy", "cómputo"], ["copy", "raw"], ["raw", "core", "CTAS"], ["rm", "wh", "freno de créditos"]],
        },
        "datos": [
            {"nombre": "Viajes de taxis amarillos de NYC (TLC), enero–marzo de 2024", "url": "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet", "nota": "Los mismos de la Misión 01. Cambia el mes en la URL (2024-02, 2024-03). Si ya hiciste la Misión 01, tu script `ingest.py` los trae; si no, el paso 3 te da un camino alterno."},
            {"nombre": "Catálogo de zonas de taxis", "url": "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv", "nota": "265 zonas con borough y service zone. Incluye valores literales `Unknown` y `N/A`."},
            {"nombre": "Clima histórico por hora (Open-Meteo)", "url": "https://archive-api.open-meteo.com/v1/archive?latitude=40.7128&longitude=-74.0060&start_date=2024-01-01&end_date=2024-03-31&hourly=temperature_2m,precipitation&timezone=America%2FNew_York", "nota": "JSON con 2 184 horas (91 días × 24)."},
        ],
        "preguntate": [
            "Snowflake vive en **otra cuenta de AWS**. ¿Cómo entra a tu bucket sin que le des una llave? ¿Qué le impide entrar a *otra* carpeta?",
            "Si ejecutas dos veces el mismo `COPY INTO`, ¿cuántas filas tendrás? ¿Cómo lo sabe Snowflake?",
            "¿Qué significa **una fila** en tu tabla de hechos (grano)? ¿Qué se rompe si mezclas dos granos en la misma tabla?",
            "¿Por qué separar *raw* de *core*? ¿Qué haces si mañana descubres que una regla de limpieza estaba mal?",
            "¿Cuánto cuesta una consulta en Snowflake? ¿Y en Athena? ¿De qué depende cada una?",
            "Un warehouse grande, ¿siempre es más rápido? ¿Siempre es más caro?",
            "¿Qué pasa si te olvidas de apagar el warehouse? ¿Y cuando se acabe tu prueba gratis?",
            "Snowflake no impone las llaves foráneas. ¿Entonces para qué las modelas, y cómo compruebas que no hay huérfanos?",
            "Si llega un archivo nuevo cada hora, ¿qué cambia entre un `COPY INTO` programado, Snowpipe y leer Iceberg sin mover datos?",
        ],
        "misiones": [
            # ===================================================================== 0
            {"id": "arranque", "fase": "0 · Arranca y piensa primero", "titulo": "Arranque de sesión: tu terminal conectada a AWS", "tiempo": "5 min", "bloques": [
                {"t": "txt", "md": "Esto lo harás **cada vez que te sientes a trabajar**. Abre **la terminal de tu computador** (en VS Code: *Terminal → New Terminal*), no *CloudShell*. Además abre **Snowflake** en el navegador: esta misión usa dos lugares y las etiquetas de color te dicen cuál."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Cada vez que te sientes a trabajar", "code": "cd ~/de-lab                       # tu carpeta de trabajo (la creaste en la Sala de máquinas)\naws sso login --profile admin     # se abre el navegador: confirma el inicio de sesión\nexport AWS_PROFILE=admin          # esta terminal usará el perfil admin (se olvida al cerrarla)\naws sts get-caller-identity       # debe mostrar tu cuenta; si falla, repite el login"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Solo la primera vez: la carpeta de esta misión", "code": "mkdir -p misiones/p02/docs misiones/p02/sql    # -p crea también las carpetas intermedias\ncd misiones/p02                                 # desde aquí trabajas toda la misión"},
                {"t": "tabla", "cols": ["Etiqueta", "En esta misión sirve para"], "filas": [
                    ["@lugar:local", "Comandos de AWS y de Python: subir los archivos a S3 y mirar tu bucket."],
                    ["@lugar:aws", "Clics en la consola web de AWS: crear el bucket, la política y el rol de IAM."],
                    ["@lugar:snowflake", "**Todo el SQL de Snowflake**, en una hoja de trabajo (*Worksheet*) del navegador."],
                ]},
                {"t": "check", "md": "`get-caller-identity` imprime un JSON con tu `Account` (12 dígitos) y un `Arn` que contiene `AWSReservedSSO_AdministratorAccess`. Si dice *Token has expired*, repite el `aws sso login`."},
            ]},
            {"id": "diseno", "fase": "0 · Arranca y piensa primero", "titulo": "Dibuja el flujo y escribe el grano antes de construir", "tiempo": "25 min", "bloques": [
                {"t": "txt", "md": "Un [[Data warehouse|almacén de datos]] está pensado para que **muchas personas hagan preguntas de negocio** con SQL: columnas ordenadas, nombres claros y cómputo que se enciende cuando hace falta. Un lago guarda archivos; un almacén los vuelve **tablas que se entienden**. Antes de crear nada, dibuja el camino."},
                {"t": "tarea", "md": "Crea `docs/diseno.md` (dentro de `~/de-lab/misiones/p02/`, con VS Code) y responde:\n\n- **Diagrama** (una foto del dibujo sirve): de S3 a las tablas que usará el analista. Marca **quién da permiso a quién**.\n- **El grano.** Completa la frase: «una fila de mi tabla de hechos es …». Compara dos candidatos: *un viaje* y *una zona por hora*. ¿Con cuál puedes contestar «ingreso por zona y por mes»? ¿Con cuál puedes contestar «propina con lluvia»?\n- **Tres alternativas de carga** para cuando lleguen archivos nuevos cada mes (la más simple, la más «en tiempo real» y una que **no mueva datos**). ¿Cuál esperas elegir y por qué?"},
                {"t": "ask", "md": "¿Qué parte de tu diseño es **la más frágil**? ¿Qué harías para que no te despierte a las 3 a.m.?"},
            ]},
            # ===================================================================== 1
            {"id": "datos-s3", "fase": "1 · Tus datos en S3 y tu warehouse", "titulo": "Vuelve a poner los datos de Taxi City en S3", "tiempo": "40 min", "bloques": [
                {"t": "txt", "md": "El teardown de la Misión 01 **borró su bucket**: ahora creas uno nuevo, `p02`, y lo vuelves a llenar con **los mismos cinco archivos**. Es la prueba de que tu ingesta era **reproducible**. Si no hiciste la Misión 01, hay un camino alterno más abajo."},
                {"t": "consola", "donde": "aws", "titulo": "Crear el bucket (S3)", "pasos": [
                    "En la consola de AWS elige la región **us-east-1** y abre **S3 → Create bucket** (*General purpose*).",
                    "Nombre: `delab-p02-<tus-iniciales>-<4 números>` (minúsculas, sin espacios). Anótalo: es tu `TU-BUCKET`.",
                    "Deja **ACLs disabled**, las **4 casillas de Block Public Access marcadas**, *Versioning* desactivado y cifrado **SSE-S3**.",
                    "**Tags**: `project=delab` y `pipeline=p02`. **Create bucket**.",
                ]},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Prepara la carpeta y tus variables (cambia TU-BUCKET)", "code": "cd ~/de-lab/misiones/p02\nprintf 'DELAB_BUCKET=TU-BUCKET\\nAWS_PROFILE=admin\\n' > .env     # .env está en tu .gitignore\nset -a; source .env; set +a                                    # carga las variables en esta terminal\necho $DELAB_BUCKET $AWS_PROFILE"},
                {"t": "nota", "titulo": "¿Por qué `admin` y no un rol limitado?", "md": "El mínimo privilegio para **subir** archivos ya lo practicaste en la Misión 01. Aquí usas `admin` para ir más rápido y practicar el permiso **nuevo** y delicado: el que le das a **Snowflake**. En un equipo real, subir y leer serían roles distintos."},
                {"t": "txt", "md": "**Camino A · hiciste la Misión 01.** Copia tu `ingest.py` y córrelo contra el bucket nuevo (idempotente: se puede repetir sin miedo)."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Camino A: reutiliza tu ingesta de la Misión 01", "code": "cd ~/de-lab/misiones/p02\nuv init --bare                       # solo crea pyproject.toml\nuv add requests boto3                # las dos librerías que usa ingest.py\ncp ../p01/ingest.py .                # tu ingesta idempotente\nuv run python ingest.py --dry-run    # solo muestra qué haría\nuv run python ingest.py --months 2024-01 2024-02 2024-03"},
                {"t": "txt", "md": "**Camino B · no hiciste la Misión 01.** Guarda este script como `seed.sh` y ejecútalo. Trae los cinco archivos de sus fuentes oficiales y los sube con la **misma estructura de carpetas**."},
                {"t": "code", "lang": "bash", "donde": "archivo", "titulo": "seed.sh (guárdalo en misiones/p02/)", "code": SEED},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Camino B: ejecuta el script", "code": "cd ~/de-lab/misiones/p02\nset -a; source .env; set +a\nbash seed.sh"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Compruébalo (cualquiera de los dos caminos)", "code": "aws s3 ls s3://$DELAB_BUCKET/raw/ --recursive --summarize --profile admin"},
                {"t": "check", "md": "Aparecen **5 objetos** (`Total Objects: 5`): tres Parquet en `raw/tlc_trips/year=2024/month=01|02|03/`, uno en `raw/taxi_zones/` y uno en `raw/weather/`. Los tamaños son los de la Misión 01: enero **49 961 641** bytes, febrero **50 349 284**, marzo **60 078 280**, zonas **12 331**."},
                {"t": "warn", "md": "Si `uv run python ingest.py` dice `AccessDenied` o `ExpiredToken`, tu sesión caducó: repite el *Arranque*. Si dice que no encuentra `DELAB_BUCKET`, recarga el `.env` con `set -a; source .env; set +a`."},
                {"t": "cost", "md": "Son ≈ 160 MB en S3: **centavos al mes**. El costo de esta misión está en Snowflake, no aquí."},
                {"t": "ask", "md": "¿Qué te dio tener **tu propio script** de la Misión 01 en vez de copiar los archivos a mano? ¿Qué habría pasado si tu ingesta no fuera idempotente al correrla en un bucket que ya tiene datos?"},
            ]},
            {"id": "snow-base", "fase": "1 · Tus datos en S3 y tu warehouse", "titulo": "Tu cuenta de Snowflake, tu warehouse y su freno", "tiempo": "30 min", "bloques": [
                {"t": "txt", "md": "[[Snowflake]] separa el **almacenamiento** (tus tablas) del **cómputo** (el [[Virtual warehouse|warehouse]]). El warehouse es como el **taxímetro**: corre y cobra solo mientras lo usas. Por eso lo crearás **apagado**, con [[Auto-suspend|auto-suspend]] de 60 s y un [[Resource monitor|resource monitor]] que lo frena al llegar a un tope de créditos."},
                {"t": "consola", "donde": "snowflake", "titulo": "Activa tu prueba y abre una hoja SQL", "pasos": [
                    "Si **aún no tienes cuenta**: abre `https://signup.snowflake.com/`. Edición **Enterprise**, nube **AWS** y la región más cercana a `us-east-1` (**US East · N. Virginia**, si aparece). Verifica tu correo y crea usuario y contraseña.",
                    "Activa **MFA** con una app autenticadora o una *passkey* (Duo no está disponible en cuentas de prueba).",
                    "Entra a la interfaz web (*Snowsight*) y abre **Projects → Worksheets → + → SQL Worksheet**. Si el menú se ve distinto, busca «Worksheets».",
                    "Arriba a la derecha comprueba que tu rol sea **ACCOUNTADMIN** (el de una cuenta de prueba recién creada).",
                ]},
                {"t": "warn", "md": "**ACCOUNTADMIN** puede hacerlo todo; en una empresa casi nadie trabaja con ese rol a diario. Aquí lo usas porque crear integraciones y monitores lo exige. Más adelante en el programa practicarás roles y permisos finos."},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "01_warehouse_monitor.sql (pégalo en la hoja y ejecútalo todo: flecha junto a ▶ → Run All)", "code": SQL_WH},
                {"t": "check", "md": "Las tres últimas sentencias muestran: tu warehouse `DELAB_P02_WH` en estado **SUSPENDED**, tamaño **X-Small** y *auto_suspend* **60**; el monitor `DELAB_P02_RM` con cuota de **3** créditos; y los esquemas `RAW` y `CORE` dentro de `DELAB_P02`."},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "Si tu cuenta trae un warehouse de ejemplo (p. ej. COMPUTE_WH)", "code": "SHOW WAREHOUSES;\n-- Si alguno tiene un auto_suspend largo, bájalo para que no gaste de más:\nALTER WAREHOUSE COMPUTE_WH SET AUTO_SUSPEND = 60;   -- cambia el nombre si el tuyo es otro"},
                {"t": "cost", "md": "Un warehouse **XSMALL** consume ≈ **1 crédito por hora encendido** (documentado). Tu prueba trae créditos gratis (mira *Admin → Cost Management*; la cantidad depende de tu cuenta). Con el monitor en 3 créditos y el warehouse apagándose solo, esta misión no debería pasar de **1–3 créditos**."},
                {"t": "ask", "md": "El warehouse nació apagado. ¿Qué pasará con la primera consulta que ejecutes? ¿Y qué pasa 60 segundos después de la última?"},
            ]},
            # ===================================================================== 2
            {"id": "iam-snow", "fase": "2 · Acceso a S3 sin llaves", "titulo": "En AWS: una política y un rol para que Snowflake lea raw/", "tiempo": "35 min", "bloques": [
                {"t": "txt", "md": "Snowflake corre en **su propia cuenta de AWS**; tu bucket está en la tuya. No le vas a entregar llaves (se filtran y no caducan). Crearás un **rol** que dice: «deja que *esa identidad de Snowflake* lo use, con una **contraseña compartida** (*external ID*), solo para **leer** `raw/`». Es como la llave de un valet: solo abre el auto y solo ese rato."},
                {"t": "tabla", "cols": ["Pieza", "Dónde vive", "Qué hace"], "filas": [
                    ["**Política** `delab-p02-snowflake-read`", "@lugar:aws", "Lista de permisos: leer objetos de `raw/` y listar esa carpeta. Nada de escribir ni borrar."],
                    ["**Rol** `delab-p02-snowflake-role`", "@lugar:aws", "La identidad con esa política. Solo la puede usar quien su *política de confianza* autorice."],
                    ["**Storage integration**", "@lugar:snowflake", "Apunta al rol y fija las carpetas permitidas. Es el pase de visitante."],
                    ["**Stage**", "@lugar:snowflake", "Un atajo con nombre a una carpeta de S3, que usa la integración."],
                ]},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Tu número de cuenta de AWS (lo usarás en varios pasos)", "code": "aws sts get-caller-identity --query Account --output text --profile admin"},
                {"t": "consola", "donde": "aws", "titulo": "Política (IAM → Policies → Create policy)", "pasos": [
                    "Pestaña **JSON**, pega la política de abajo y **reemplaza `TU-BUCKET`** por tu bucket (aparece en **tres** líneas).",
                    "**Next** → nombre `delab-p02-snowflake-read` → **Create policy**.",
                ]},
                {"t": "code", "lang": "json", "donde": "aws", "titulo": "delab-p02-snowflake-read (pégala en la pestaña JSON de la consola)", "code": POLICY},
                {"t": "nota", "titulo": "Por qué no hay `PutObject`", "md": "Snowflake solo va a **cargar** datos hacia sus tablas: le basta con leer. Si algún día necesitara exportar datos a tu bucket, le darías un permiso **adicional** y en otra carpeta, no uno general. Y `ListBucket` va limitado al prefijo `raw/`: no puede ni *ver* lo que haya en otras carpetas."},
                {"t": "consola", "donde": "aws", "titulo": "Rol (IAM → Roles → Create role)", "pasos": [
                    "**Trusted entity type**: *AWS account* → *This account* → **Next**. (Es provisional: en el siguiente paso cambiarás en quién confía el rol.)",
                    "Busca y marca `delab-p02-snowflake-read` → **Next**.",
                    "Nombre del rol: `delab-p02-snowflake-role` → **Create role**.",
                    "Ábrelo y **copia su ARN** (algo como `arn:aws:iam::123456789012:role/delab-p02-snowflake-role`).",
                ]},
                {"t": "tarea", "md": "En `docs/iam-snowflake.md` escribe, **con tus palabras**, qué permite cada una de las tres declaraciones de la política y por qué cada una apunta a un recurso distinto (`…/raw/*` frente al bucket entero). Pega también el ARN de tu rol."},
                {"t": "check", "md": "El rol aparece en *IAM → Roles* con **una** política adjunta (`delab-p02-snowflake-read`) y su ARN termina en `:role/delab-p02-snowflake-role`."},
                {"t": "warn", "md": "Si el editor JSON marca error al crear la política, revisa que reemplazaste `TU-BUCKET` en las **tres** líneas y que no quedaron comas de más. Si dice que el nombre ya existe, ya la creaste antes: ábrela y compárala."},
                {"t": "ask", "md": "¿Por qué la política **no** deja a Snowflake escribir ni borrar? ¿Quién debería poder borrar el bucket y en qué momento?"},
            ]},
            {"id": "integration", "fase": "2 · Acceso a S3 sin llaves", "titulo": "En Snowflake: la integración, el cierre del círculo y el stage", "tiempo": "35 min", "bloques": [
                {"t": "txt", "md": "Ahora el lado de Snowflake. Una [[Storage integration]] **genera** la identidad y la contraseña compartida (*external ID*) que tu rol de AWS debe esperar. El orden importa: primero creas la integración, **de ella lees dos valores**, y vuelves a AWS a pegarlos para que el rol confíe en Snowflake."},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "02a_integration.sql (reemplaza TU_CUENTA y TU-BUCKET; nueva hoja o la misma)", "code": SQL_INT},
                {"t": "consola", "donde": "snowflake", "titulo": "Copia los dos valores que necesita AWS", "pasos": [
                    "En el resultado de `DESC INTEGRATION` busca la fila **STORAGE_AWS_IAM_USER_ARN** y copia su columna `property_value`.",
                    "Busca la fila **STORAGE_AWS_EXTERNAL_ID** y copia también su `property_value`. No los publiques en ningún lado: son específicos de tu integración.",
                ]},
                {"t": "code", "lang": "json", "donde": "aws", "titulo": "Política de confianza (pega los dos valores en lugar de PEGA-AQUI…)", "code": TRUST},
                {"t": "consola", "donde": "aws", "titulo": "Pega la política de confianza (IAM → Roles)", "pasos": [
                    "Abre el rol `delab-p02-snowflake-role` → pestaña **Trust relationships** → **Edit trust policy**.",
                    "Borra lo que hay, pega el JSON de arriba con tus dos valores y pulsa **Update policy**.",
                    "Espera 10–30 segundos: los cambios de IAM tardan un poco en propagarse.",
                ]},
                {"t": "txt", "md": "Con la confianza ya puesta, Snowflake puede asumir el rol. Crea los **formatos de archivo** (cómo leer cada tipo) y el **stage**, y prueba con `LIST`."},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "02b_stage.sql (reemplaza TU-BUCKET)", "code": SQL_STAGE},
                {"t": "check", "md": "`LIST @S3_RAW` devuelve **5 filas** con nombres que empiezan en `s3://TU-BUCKET/raw/…` y los mismos tamaños de tus archivos (enero 49 961 641 bytes, zonas 12 331…)."},
                {"t": "hint", "niveles": list(H_INT)},
                {"t": "tarea", "md": "**Prueba negativa.** Intenta crear un stage hacia una carpeta que **no** autorizaste (con tu bucket y la carpeta `otra-carpeta/`). Debe **fallar**. Anota el mensaje en `docs/iam-snowflake.md` y explica **qué dos barreras** distintas existen (una en Snowflake, otra en AWS).", "lang": "sql", "donde": "snowflake", "titulo": "Prueba negativa (debe fallar)", "code": "CREATE STAGE IF NOT EXISTS PRUEBA_FUERA\n  URL = 's3://TU-BUCKET/otra-carpeta/'\n  STORAGE_INTEGRATION = DELAB_P02_S3;"},
                {"t": "enlaces", "items": [["https://docs.snowflake.com/en/user-guide/data-load-s3-config-storage-integration", "📘 Doc oficial: integración con S3"]]},
                {"t": "ask", "md": "¿Qué dos barreras impiden que Snowflake lea otra carpeta de tu bucket? ¿Cuál endurecerías primero si el bucket tuviera datos de clientes?"},
            ]},
            # ===================================================================== 3
            {"id": "raw-viajes", "fase": "3 · Carga a raw", "titulo": "Carga los viajes con COPY INTO", "tiempo": "50 min", "bloques": [
                {"t": "txt", "md": "El stage es el atajo; **`COPY INTO`** es la copiadora que trae los datos de los archivos a una tabla. Snowflake **apunta qué archivos ya cargó** y no los repite. Primero mira qué columnas ve dentro del Parquet: te servirán los **nombres exactos**."},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "03a_infer_schema.sql", "code": SQL_INFER},
                {"t": "tabla", "cols": ["En Athena (Misión 01)", "En Snowflake"], "filas": [
                    ["`bigint`, `int`", "`INTEGER` (un `NUMBER` sin decimales)"],
                    ["`double`", "`FLOAT`"],
                    ["`timestamp`", "`TIMESTAMP_NTZ` (sin zona horaria)"],
                    ["`string`", "`STRING` (o `VARCHAR`)"],
                ]},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "03b_create_raw_trips.sql (la tabla raw: dos columnas extra dicen de qué archivo y mes vino cada fila)", "code": SQL_RAW_DDL},
                {"t": "tarea", "md": "Guarda el esqueleto como `sql/03c_copy_trips.sql`, **completa los 3 TODO** y ejecútalo en tu hoja de Snowflake. Cada fila del Parquet llega como un objeto (`$1`) y tú sacas cada campo por su nombre.", "lang": "sql", "donde": "snowflake", "titulo": "03c_copy_trips.sql (esqueleto)", "code": SQL_COPY_SKEL},
                {"t": "hint", "niveles": list(H_COPY_NAMES)},
                {"t": "hint", "niveles": list(H_COPY_META)},
                {"t": "hint", "niveles": list(H_COPY_MONTH)},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "03d_checks.sql · cuentas, historial y auditoría de NULLs", "code": SQL_CHECKS},
                {"t": "check", "md": "**Filas por mes:** **2 964 624** · **3 007 526** · **3 582 628** (las mismas de la Misión 01; suman **9 554 778**). El historial muestra **3 archivos** con estado `LOADED`. En la auditoría ninguna columna tiene 0 no nulos, y `passenger_count` tiene **8 802 816** (los 751 962 nulos que viste en la Misión 01 son datos reales, no un error tuyo)."},
                {"t": "tarea", "md": "**Ejecuta el MISMO `COPY INTO` otra vez.** Anota en `docs/copy.md`: ¿qué dice el resultado? ¿Cambió el conteo de la tabla? ¿Cómo lo supo Snowflake? (Busca *load metadata* en la documentación del `COPY INTO` y qué hace la opción `FORCE`.)"},
                {"t": "warn", "md": "**No uses `FORCE = TRUE`** a menos que quieras cargar de nuevo todos los archivos y **duplicar ≈ 9,5 millones de filas**. Si te equivocas, `CREATE OR REPLACE TABLE` (el DDL de arriba) y vuelve a cargar."},
                {"t": "warn", "md": "Si la **auditoría** muestra una columna con **0** valores no nulos, un nombre del `COPY` está mal escrito (por ejemplo, `ratecodeid` con mayúsculas distintas). Corrige el nombre, recrea la tabla con el DDL y recarga."},
                {"t": "cost", "md": "Esta carga son unos segundos o pocos minutos de un warehouse XS: se factura **por segundo**, con un **mínimo de 60 s** cada vez que el warehouse se enciende. Anota cuánto tardó (en el historial de consultas) para tu ficha."},
                {"t": "ask", "md": "¿Qué pasa si la TLC republica marzo **con el mismo nombre de archivo** pero con datos corregidos? ¿Cómo distinguirías, en tu tabla, las filas del archivo viejo de las del nuevo?"},
            ]},
            {"id": "raw-zonas-clima", "fase": "3 · Carga a raw", "titulo": "Zonas, clima en VARIANT y errores a propósito", "tiempo": "55 min", "bloques": [
                {"t": "txt", "md": "Las zonas son un CSV pequeño. El clima es un **JSON** que guardarás **entero en una sola columna `VARIANT`** y al que le darás forma al consultar ([[Semi-structured data|*schema-on-read*]]). Un CSV no tiene nombres de campo como el Parquet: se lee **por posición** (`$1`, `$2`…)."},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "04a_zones.sql", "code": SQL_ZONES},
                {"t": "check", "md": "**265** zonas. Las filas 1, 264 y 265 son `EWR`, `Unknown` y `N/A`: la 265 trae el **texto** `N/A` en `borough`, **no un nulo**."},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "04b_weather.sql", "code": SQL_WEATHER},
                {"t": "check", "md": "Zona horaria `America/New_York`, desfase `-18000` segundos y **2184** horas (las mismas de la Misión 01)."},
                {"t": "tarea", "md": "Escribe, en tu hoja, un `SELECT` que convierta ese JSON en **2184 filas** con tres columnas: `hour_ts` (una marca de tiempo), `temp_c` y `precip_mm`. Es la base de `dim_hour`. Guárdalo como `sql/04c_flatten.sql`."},
                {"t": "hint", "niveles": list(H_FLATTEN)},
                {"t": "tabla", "cols": ["En Athena (Misión 01)", "En Snowflake"], "filas": [
                    ["`json_extract(line, '$.hourly.time')`", "`v:hourly:time`"],
                    ["`CROSS JOIN UNNEST(a, b, c)`", "`LATERAL FLATTEN(input => …)` y `GET(lista, t.index)`"],
                    ["`CAST(x AS ARRAY(DOUBLE))`", "`x::FLOAT` sobre cada elemento"],
                ]},
                {"t": "txt", "md": "Ahora **rompe un `COPY` a propósito** para aprender a leer sus errores. La tabla de abajo tiene un defecto: `borough` es número, pero el CSV trae texto. Ejecuta A, B, C y D **en orden** y anota qué pasa."},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "05_copy_errors.sql", "code": SQL_ERR},
                {"t": "tarea", "md": "En `docs/errores-copy.md` responde: (1) ¿qué dice el mensaje de A y qué valor lo provocó? (2) ¿qué te da B que A no te da? (3) ¿cuántas filas cargó C y qué dice el historial en D? (4) ¿cuándo usarías cada `ON_ERROR` en un pipeline diario?"},
                {"t": "check", "md": "A falla con un mensaje parecido a *Numeric value 'EWR' is not recognized* (el valor puede variar). B devuelve **una fila por cada error** con el archivo, la línea y la columna. D muestra cuántas filas se analizaron y el primer error."},
                {"t": "ask", "md": "¿Cuándo preferirías `ABORT_STATEMENT` y cuándo `CONTINUE`? ¿Qué le pasa a tu reporte diario si eliges `CONTINUE` y **nadie mira el historial**?"},
            ]},
            # ===================================================================== 4
            {"id": "dims", "fase": "4 · Modelo estrella", "titulo": "Modela primero y crea las cuatro dimensiones", "tiempo": "40 min", "bloques": [
                {"t": "txt", "md": "En un [[Star schema|modelo estrella]] hay una [[Fact table|tabla de hechos]] (**eventos medibles**: aquí, los viajes) rodeada de [[Dimension table|dimensiones]] (el **contexto** para filtrar y agrupar: zona, fecha, hora, forma de pago). Antes de escribir SQL, decide el [[Grain|grano]]: **qué significa una fila** de la tabla de hechos."},
                {"t": "tarea", "md": "En `docs/modelo.md` escribe: (1) el **grano** de `fact_trip` en una frase; (2) para cada dimensión, su **llave** y por qué es una buena llave (¿natural o [[Surrogate key|sustituta]]?); (3) por qué `dim_hour` lleva la **temperatura y la lluvia** en vez de que el hecho las guarde; (4) un dibujo de la estrella con la tabla de hechos al centro."},
                {"t": "tabla", "cols": ["Tabla", "Una fila es…", "Llave", "Filas esperadas"], "filas": [
                    ["`fact_trip`", "un viaje que pasó las reglas R1–R4", "(no hay llave natural en la fuente)", "se calcula en el siguiente paso"],
                    ["`dim_zone`", "una zona de taxi", "`zone_key`", "265"],
                    ["`dim_date`", "un día entre 2024-01-01 y 2024-03-31", "`date_key` (AAAAMMDD)", "91"],
                    ["`dim_hour`", "una hora con su clima", "`hour_key` (marca de tiempo)", "2184"],
                    ["`dim_payment`", "una forma de pago", "`payment_key`", "8"],
                ]},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "06a_dims_given.sql · las dos dimensiones que son solo copiar o escribir", "code": SQL_DIMS_GIVEN},
                {"t": "tarea", "md": "Guarda el esqueleto como `sql/06_dims.sql`, **completa los 5 TODO** y ejecútalo: te faltan `dim_date` (un calendario inventado con un generador) y `dim_hour` (el clima, con tu `FLATTEN`).", "lang": "sql", "donde": "snowflake", "titulo": "06_dims.sql (esqueleto)", "code": SQL_DIMS_SKEL},
                {"t": "hint", "niveles": list(H_DIMDATE)},
                {"t": "hint", "niveles": list(H_DIMHOUR)},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "06b_dims_check.sql", "code": SQL_DIMS_CHECK},
                {"t": "check", "md": "Los cuatro conteos son **265**, **91**, **2184** y **8** (siete formas de pago más la fila `-1` de «Sin clasificar»)."},
                {"t": "enlaces", "items": [["https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf", "📘 Diccionario de datos de la TLC (códigos de pago)"]]},
                {"t": "ask", "md": "`dim_payment` tiene una fila `-1` «Sin clasificar». ¿Por qué es mejor que dejar un `NULL` en el hecho? ¿Qué le pasa a un `JOIN` interno con las filas que tienen `NULL`?"},
            ]},
            {"id": "fact", "fase": "4 · Modelo estrella", "titulo": "La tabla de hechos, las filas rechazadas y la conciliación", "tiempo": "45 min", "bloques": [
                {"t": "txt", "md": "Ahora la tabla de hechos: un viaje por fila, con **las llaves de cada dimensión** y solo los números que se suman o se promedian. Aplicas las mismas reglas **R1–R4** de la Misión 01, pero esta vez lo que no entra **no se borra**: queda en una tabla de rechazadas, con la regla que incumplió (una [[Quarantine|cuarentena]])."},
                {"t": "tarea", "md": "Guarda el esqueleto como `sql/07_fact.sql`, **completa los 6 TODO** y ejecútalo.", "lang": "sql", "donde": "snowflake", "titulo": "07_fact.sql (esqueleto)", "code": SQL_FACT_SKEL},
                {"t": "hint", "niveles": list(H_FACT)},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "07b_rejected_checks.sql · las rechazadas y cuatro comprobaciones", "code": SQL_REJ},
                {"t": "check", "md": "**Conciliación:** `raw` **9 554 778** = `hechos` **9 233 339** + `rechazadas` **321 439**. Hechos por mes: **2 872 077** · **2 906 442** · **3 454 820** (iguales a tu tabla curated de la Misión 01). La regla `R1 fuera de mes` rechaza **56** filas (18 + 15 + 23 de la Misión 01). Los **cinco** conteos de huérfanos son **0**."},
                {"t": "nota", "titulo": "Snowflake no impone las llaves foráneas", "md": "Puedes *declarar* llaves primarias y foráneas, pero Snowflake **no las hace cumplir** (solo `NOT NULL` se impone). Por eso la comprobación de **huérfanos** la haces tú: si no, un hecho puede apuntar a una zona que no existe y el `JOIN` interno lo descarta **sin avisar**."},
                {"t": "tabla", "cols": ["Athena (Trino)", "Snowflake"], "filas": [
                    ["`date_format(ts, '%Y-%m')`", "`TO_CHAR(ts, 'YYYY-MM')`"],
                    ["`date_add('month', 1, d)`", "`DATEADD(month, 1, d)`"],
                    ["`date_diff('minute', a, b)`", "`DATEDIFF('minute', a, b)`"],
                    ["`hour(ts)`", "`HOUR(ts)`"],
                    ["(no existe)", "`QUALIFY`: filtra sobre una función de ventana sin una CTE extra"],
                ]},
                {"t": "warn", "md": "Si tus **hechos no son 9 233 339**, revisa el signo de cada regla (R2 es «mayor **o igual**», R4 es «mayor» a secas) y que R1 sume **un** mes. Si `raw ≠ hechos + rechazadas`, falta o sobra una condición entre las dos tablas."},
                {"t": "ask", "md": "¿Quién debería ver `TRIPS_REJECTED`? Si mañana el porcentaje rechazado pasa de ≈ 3,4 % a 20 %, ¿cómo te enteras **antes** que un analista?"},
            ]},
            # ===================================================================== 5
            {"id": "negocio", "fase": "5 · Preguntas del cliente", "titulo": "Q1, Q2 y Q3 sobre la estrella (y deben dar lo mismo que en Athena)", "tiempo": "35 min", "bloques": [
                {"t": "txt", "md": "Las mismas tres preguntas de la Misión 01, ahora sobre **tu modelo estrella**. Si el modelo está bien, **los números son idénticos** a los que obtuviste en Athena. Si no lo son, hay un error en tu carga, tus reglas o tus `JOIN`: ese es el valor de conciliar."},
                {"t": "tarea", "md": "Guarda el esqueleto como `sql/08_business.sql`, **completa los 7 TODO** y ejecuta cada consulta.", "lang": "sql", "donde": "snowflake", "titulo": "08_business.sql (esqueleto)", "code": SQL_BIZ_SKEL},
                {"t": "hint", "niveles": list(H_BIZ_Q2)},
                {"t": "hint", "niveles": list(H_BIZ_Q3)},
                {"t": "check", "md": "**Q1** suma por mes **78 486 550,10** (ene), **79 050 628,33** (feb) y **95 891 176,82** (mar); Manhattan en enero **58 583 728,87** y Queens **18 625 369,72** (con una tolerancia de ±0,01 por redondeo de decimales). **Q2:** sin lluvia **5 914 148** viajes y **22,51 %**; con lluvia **1 282 243** y **22,56 %**. **Q3:** Manhattan **18, 17, 19**; Queens **16, 19, 15**; con `RANK()` el resultado tiene **25 filas**."},
                {"t": "code", "lang": "text", "donde": "salida", "titulo": "Así debería verse parte de Q1 (enero)", "code": "BOROUGH     PICKUP_MONTH   INGRESOS\nManhattan   2024-01        58583728.87\nQueens      2024-01        18625369.72"},
                {"t": "tarea", "md": "Reescribe Q3 con **`QUALIFY`** (sin la CTE `ranking`) y verifica que devuelve las mismas filas. Anota en `docs/q3.md` qué versión te parece más legible y **si `QUALIFY` existiría en Athena**."},
                {"t": "ask", "md": "Una analista pregunta: «¿por qué estos números son iguales a los de Athena?». ¿Qué le contestas? ¿Y qué habrías pensado si **no** hubieran coincidido?"},
            ]},
            # ===================================================================== 6
            {"id": "opt-a", "fase": "6 · Cargas: tres caminos", "titulo": "Opción A · COPY INTO programado con una TASK", "tiempo": "25 min", "bloques": [
                {"t": "txt", "md": "Hasta ahora cargaste **a mano**. En un pipeline real, cada mes llega un archivo y alguien (o algo) debe cargarlo. Una **TASK** de Snowflake es una **alarma**: ejecuta una sentencia en un horario. La tuya corre el mismo `COPY INTO` el día 5 de cada mes. **Nace suspendida**: no correrá sola."},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "10_task.sql", "code": SQL_TASK},
                {"t": "check", "md": "`SHOW TASKS` muestra `T_CARGA_VIAJES` en estado **suspended**. Tras `EXECUTE TASK`, el historial muestra la ejecución como **SUCCEEDED**, y el conteo de `RAW_TRIPS` sigue en **9 554 778**: los tres archivos ya estaban cargados, así que `COPY INTO` **no cargó nada**. Eso es [[Idempotency|idempotencia]]."},
                {"t": "warn", "md": "Si `EXECUTE TASK` dice que no tienes privilegios, confirma que tu rol sea `ACCOUNTADMIN`. Si el historial aún no muestra la ejecución, espera unos segundos y repite el `SELECT`. **No actives** la tarea con `RESUME`: no hace falta en esta misión."},
                {"t": "cost", "md": "Cada ejecución enciende el warehouse **al menos 60 s**: ≈ 0,02 créditos en XS (aproximado). Una carga mensual cuesta casi nada, pero una tarea que corriera **cada minuto** mantendría el warehouse siempre encendido."},
                {"t": "ask", "md": "Llega un archivo de **abril** con el mismo esquema: ¿qué hace tu tarea? ¿Y qué hace si el proveedor **corrige marzo reemplazando el archivo con el mismo nombre**?"},
            ]},
            {"id": "opt-bc", "fase": "6 · Cargas: tres caminos", "titulo": "Opciones B y C (opcionales) · Snowpipe e Iceberg externo", "tiempo": "50 min", "bloques": [
                {"t": "txt", "md": "**B · [[Snowpipe]]** es un timbre: cuando llega un archivo a S3, AWS avisa a una cola ([[SQS]]) que Snowflake escucha, y un [[Pipe|pipe]] lo carga **sin que enciendas tu warehouse**. **C** es no mover nada. Haz B **si puedes** (≈ 35 min); C es de lectura y análisis (≈ 15 min)."},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "11_snowpipe.sql (reemplaza nada: usa tu stage)", "code": SQL_PIPE},
                {"t": "consola", "donde": "aws", "titulo": "Avisa a la cola de Snowflake cuando llegue un archivo (S3)", "pasos": [
                    "Abre tu bucket → pestaña **Properties** → **Event notifications** → **Create event notification**.",
                    "Nombre `snowpipe-demo`. **Prefix**: `raw/pipe_demo/`. **Event types**: *All object create events*.",
                    "**Destination**: *SQS queue* → *Enter SQS queue ARN* y pega el valor de `notification_channel` que te dio `SHOW PIPES`. **Save changes**.",
                ]},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Sube un archivo de prueba a la carpeta vigilada", "code": "cd ~/de-lab/misiones/p02\nmkdir -p data\nprintf '{\"id\": 1, \"mensaje\": \"hola desde S3\"}\\n' > data/demo1.json\naws s3 cp data/demo1.json s3://$DELAB_BUCKET/raw/pipe_demo/demo1.json --profile admin\ndate -u +%H:%M:%S      # anota la hora: es el inicio de tu medición de latencia"},
                {"t": "check", "md": "En **1–2 minutos** (puede tardar más), el último `SELECT` de `11_snowpipe.sql` muestra tu fila `{id: 1, mensaje: «hola desde S3»}` y `SYSTEM$PIPE_STATUS` marca `RUNNING`. **Anota los segundos** entre la subida y la columna `loaded_at`."},
                {"t": "warn", "md": "**Si no llega nada** tras 5 minutos: (1) ¿pegaste el ARN de `notification_channel` completo en la notificación de S3? (2) ¿el prefijo es exactamente `raw/pipe_demo/`? (3) ¿subiste el archivo **después** de crear el pipe? Si lo subiste antes, ejecuta el `ALTER PIPE … REFRESH` comentado al final del archivo."},
                {"t": "cost", "md": "Snowpipe usa cómputo **sin servidor** y cobra por archivo notificado (documentado: del orden de 0,06 créditos por cada 1 000 archivos, más el cómputo). Para un archivo de prueba son centavos; con **muchísimos archivos pequeños** el costo por archivo domina. Confírmalo en la documentación."},
                {"t": "txt", "md": "**C · Iceberg externo sin mover datos.** Snowflake **lee** una tabla Iceberg que ya vive en S3 y está registrada en [[Glue Data Catalog|AWS Glue]]. Lee el boceto: **no lo ejecutes**, y cuenta cuántas piezas necesitaría."},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "12_iceberg_sketch.sql (solo lectura: NO lo ejecutes)", "code": SQL_ICE},
                {"t": "tarea", "md": "En `docs/opcion-c.md` lista **todo lo que necesitarías** para que Snowflake lea en vivo la tabla Iceberg de la Misión 01: objetos de Snowflake, roles de IAM, qué mantiene Athena y qué ve Snowflake cuando Athena escribe una versión nueva. Concluye: ¿qué ganas y qué pagas en **complejidad**?"},
                {"t": "enlaces", "items": [["https://docs.snowflake.com/en/user-guide/data-load-snowpipe-auto-s3", "📘 Doc oficial: Snowpipe con S3"], ["https://docs.snowflake.com/en/user-guide/tables-iceberg", "📘 Doc oficial: tablas Iceberg"]]},
                {"t": "ask", "md": "¿Cuándo **no** valdría la pena Snowpipe aunque «tiempo real» suene mejor? Si Athena y Snowflake leen la **misma** tabla Iceberg, ¿quién es el «dueño» de los datos?"},
            ]},
            # ===================================================================== 7
            {"id": "medir", "fase": "7 · Mide, decide y cierra", "titulo": "Mide: consultas, tamaños de warehouse y créditos", "tiempo": "45 min", "bloques": [
                {"t": "txt", "md": "Un warehouse más grande consume **más créditos por hora**, pero una consulta puede terminar **antes**. El costo de una consulta es *créditos por hora × horas que corre*. A veces más grande es más barato y a veces no. Hay que **medirlo**, como el taxímetro de tu viaje."},
                {"t": "tabla", "cols": ["Tamaño", "Créditos por hora (documentado)"], "filas": [["XSMALL", "1"], ["SMALL", "2"], ["MEDIUM", "4"], ["LARGE", "8"]]},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "09_measure.sql (por partes: primero la preparación y M1–M4)", "code": SQL_MEASURE},
                {"t": "consola", "donde": "snowflake", "titulo": "Cómo medir con rigor", "pasos": [
                    "Antes de empezar, el warehouse debe estar **suspendido** (espera un minuto sin consultar). Así todas las pruebas parten con la **caché fría**.",
                    "Corre **M1–M4 dos veces** en `XSMALL` y anota tiempo, datos escaneados y particiones. La **primera** corrida es «en frío»; la **segunda** aprovecha la caché del warehouse.",
                    "Cambia a `MEDIUM`, **espera a que se suspenda** y repite M1–M4 dos veces. Luego vuelve a `XSMALL` (última sentencia del archivo).",
                    "Abre **Monitoring → Query History**, entra a una consulta y mira su **Query Profile**: *Partitions scanned / total* y *Bytes scanned*. En M2 (solo marzo), ¿se nota la poda?",
                ]},
                {"t": "tarea", "md": "En `docs/tamanos.md` arma una tabla con una fila por **consulta × tamaño** y las columnas: segundos (1.ª y 2.ª corrida), MB escaneados, particiones escaneadas/total y **créditos estimados** (`créditos/hora × segundos / 3600`). Concluye: ¿en qué consulta compensó `MEDIUM`? ¿En cuál **no**? Y revisa `SHOW RESOURCE MONITORS`: ¿cuántos créditos llevas gastados?"},
                {"t": "warn", "md": "Las pruebas con `USE_CACHED_RESULT = FALSE` evitan que Snowflake **devuelva un resultado guardado** sin ejecutar nada. Sin eso, la segunda corrida da 0 segundos y la comparación **no vale**. **Vuelve a `XSMALL` al terminar** o el siguiente uso cuesta 4 veces más por hora."},
                {"t": "cost", "md": "El consumo **real** está en `SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY`, pero esa vista llega con **retraso (hasta unas horas)**: míralo esta noche o mañana y compáralo con tu estimación. Una consulta de 3 s cuesta casi lo mismo que una de 55 s, por el **mínimo de 60 s** al encender."},
                {"t": "tarea", "md": "Rellena la **ficha de trade-offs** (más abajo, en *Punto de decisión*) con tus números reales. Si una celda no aplica (por ejemplo, la opción C que no ejecutaste), escribe `n/a` y explica por qué en tu ADR."},
                {"t": "enlaces", "items": [["https://docs.snowflake.com/en/user-guide/warehouses-overview", "📘 Doc oficial: warehouses y créditos"], ["https://docs.snowflake.com/en/user-guide/resource-monitors", "📘 Doc oficial: resource monitors"], ["https://docs.snowflake.com/en/sql-reference/account-usage/warehouse_metering_history", "📘 Doc oficial: WAREHOUSE_METERING_HISTORY"]]},
                {"t": "ask", "md": "¿**Por qué** una consulta pequeña no se acelera 4 veces al pasar de XSMALL a MEDIUM? ¿Qué le dirías a alguien que propone «pongamos todo en LARGE por si acaso»?"},
            ]},
            {"id": "docs", "fase": "7 · Mide, decide y cierra", "titulo": "README, diagrama, ADR y commits", "tiempo": "20 min", "bloques": [
                {"t": "txt", "md": "Deja el repositorio listo para que **otra persona** lo reproduzca y entienda tus decisiones. Recuerda: los datos y el `.env` **no** se suben (tu `.gitignore` los ignora)."},
                {"t": "tarea", "md": "Crea o completa:\n\n- `README.md` de la misión: qué hace, cómo se corre (comandos y orden de las hojas SQL), tu diagrama y los **resultados de Q1–Q3**.\n- `docs/adr-002-carga.md` con la plantilla de abajo.\n- Un historial de commits con **mensajes que expliquen el porqué** (al menos 6). Sube los `.sql` y los `.md`; **no** subas el `.env`.", "lang": "markdown", "donde": "archivo", "titulo": "Plantilla ADR", "code": ADR},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Guarda tu avance", "code": "cd ~/de-lab/misiones/p02\ngit add . && git status       # .env, data/ y .venv/ no deben aparecer: los ignora .gitignore\ngit commit -m \"P02: carga S3 -> Snowflake sin llaves y modelo estrella\"\ngit push"},
                {"t": "check", "md": "`git status` **no** lista `.env` ni `data/`. `git log --oneline` cuenta la historia de tu misión y el README permite a otra persona repetir los pasos sin preguntarte nada."},
            ]},
        ],
        "decision": {
            "titulo": "¿Cómo cargas los datos?",
            "contexto": "Las tres opciones **funcionan**. La pregunta es cuál elegirías **para qué frecuencia de llegada, quién paga el cómputo y cuántas piezas quieres mantener**. Responde con tus mediciones, no con opiniones.",
            "opciones": [
                {"id": "A", "nombre": "COPY INTO programado (batch)", "desc": "Una TASK (o un orquestador) lanza `COPY INTO` en un horario y carga los archivos nuevos.", "pros": "Simple, predecible y fácil de depurar; cada carga es una consulta con su historial. Idempotente por archivo.", "contras": "Enciende un warehouse en cada ejecución (mínimo 60 s); la **latencia** es la del horario; un archivo corregido con el mismo nombre exige cuidado."},
                {"id": "B", "nombre": "Snowpipe (carga continua por eventos)", "desc": "S3 avisa a una cola SQS y un pipe carga cada archivo apenas llega, con cómputo sin servidor.", "pros": "Latencia de ≈ un minuto sin encender tu warehouse; sin horarios que mantener.", "contras": "Más piezas (pipe, cola, notificación de S3); cobra por archivo (muchos archivos pequeños pesan); más difícil de depurar."},
                {"id": "C", "nombre": "Tabla Iceberg externa sin mover datos", "desc": "Snowflake lee en vivo una tabla Iceberg que ya vive en S3 y está registrada en un catálogo (AWS Glue).", "pros": "No copias datos: un solo dueño y una sola copia, y varios motores pueden leerla.", "contras": "Más objetos y roles de IAM; Snowflake solo lee y debe refrescar para ver versiones nuevas; menos funciones que con una tabla propia de Snowflake."},
            ],
            "instruccion": "Mide lo que puedas: A en la Misión («COPY INTO» y TASK), B si hiciste el pipe, y C solo en papel (escribe `n/a` en lo que no ejecutaste y explica por qué en tu ADR).",
            "filas": [
                "**Latencia**: del archivo en S3 a «consultable» (segundos o minutos)",
                "Cómputo de la carga de los **3 meses** (segundos y créditos estimados)",
                "Costo de cargar **un archivo pequeño** (créditos aproximados)",
                "Qué pasa si el **mismo archivo** se carga dos veces",
                "Qué pasa si llega una **columna nueva** en el archivo",
                "**Piezas** que mantienes (objetos de Snowflake y de AWS)",
                "Dónde vive el dato y **quién lo escribe**",
                "Qué pasa si **te olvidas** de apagarlo (créditos por mes)",
                "Tu veredicto en una frase",
            ],
        },
        "cierre": {
            "entrega": [
                "**Warehouse seguro:** XSMALL, `AUTO_SUSPEND = 60` y un resource monitor asignado (evidencia: `SHOW WAREHOUSES` y `SHOW RESOURCE MONITORS`).",
                "**Acceso sin llaves:** storage integration + rol de IAM de **solo lectura** a `raw/` con *external ID*, y la prueba negativa documentada.",
                "**Tablas raw cuadradas con la fuente:** 2 964 624 · 3 007 526 · 3 582 628 viajes, 265 zonas y 2184 horas de clima en `VARIANT`.",
                "**Carga idempotente:** el mismo `COPY INTO` ejecutado dos veces no duplica (con tu explicación de por qué).",
                "**Errores leídos:** `docs/errores-copy.md` con ABORT, `VALIDATION_MODE` y `CONTINUE`.",
                "**Modelo estrella** con grano declarado, cuatro dimensiones y `fact_trip` (9 233 339 filas), sin huérfanos y con la tabla de rechazadas (321 439).",
                "**Q1–Q3 sobre la estrella** con los mismos resultados que en Athena y Q3 con `QUALIFY`.",
                "**Una TASK** probada con `EXECUTE TASK` (y, si pudiste, un Snowpipe con su latencia medida).",
                "**Ficha de trade-offs, ADR y `docs/tamanos.md`** con números propios, y el historial de commits.",
                "**Teardown verificado** (todo lo de abajo) y la factura revisada al día siguiente.",
            ],
            "teardown": [
                {"t": "Guarda tus evidencias: tiempos de la carga, capturas del *Query Profile*, `docs/tamanos.md` y el ADR **en el repositorio**. Después de borrar no podrás recuperarlas."},
                {"t": "**Snowflake** (en una hoja): borra primero la tarea y el pipe, luego la base con todo lo que contiene, el warehouse, el monitor y la integración. Ese orden evita errores de dependencias.", "lang": "sql", "donde": "snowflake", "titulo": "13_teardown.sql", "code": SQL_TEAR},
                {"t": "**Snowflake · comprueba:** las cuatro sentencias `SHOW` del final no deben listar nada llamado `DELAB_P02…`. Tu **prueba de 30 días sigue corriendo**: no hace falta borrar la cuenta, pero con todo apagado no gasta créditos."},
                {"t": "**Consola de AWS** → S3 → tu bucket → *Properties* → *Event notifications*: elimina `snowpipe-demo` (si hiciste la opción B)."},
                {"t": "S3: vacía y elimina el bucket completo (usa tu perfil `admin`).", "lang": "bash", "donde": "local", "titulo": "S3", "code": "cd ~/de-lab/misiones/p02\nset -a; source .env; set +a     # recarga DELAB_BUCKET (por si abriste una terminal nueva)\naws s3 rm s3://$DELAB_BUCKET --recursive --dryrun --profile admin    # mira qué borraría\naws s3 rb s3://$DELAB_BUCKET --force --profile admin"},
                {"t": "**Consola de AWS** → IAM (higiene, no cuesta): elimina el rol `delab-p02-snowflake-role` y la política `delab-p02-snowflake-read`. Sin el rol, la integración ya no podría leer nada aunque existiera."},
                {"t": "Local: borra los datos descargados.", "lang": "bash", "donde": "local", "titulo": "Local", "code": "rm -rf ~/de-lab/misiones/p02/data"},
                {"t": "**Mañana**, revisa *Billing → Bills* o *Cost Explorer* (consola de AWS) y, en Snowflake, *Admin → Cost Management*: no debe aparecer consumo nuevo. Anota los créditos totales de la misión en tu README."},
            ],
            "retro": [
                "¿Qué paso del acceso sin llaves te costó más y qué aprendiste del error?",
                "¿Qué te sorprendió al comparar el costo y el tiempo entre tamaños de warehouse?",
                "¿Qué concepto sientes que aún no podrías explicar sin mirar tus notas?",
            ],
            "pitch": {
                "guia": "En 30 segundos explica **cómo entra Snowflake a tu bucket sin que le des ninguna llave**.",
                "ejemplo": "Creé un rol de IAM de solo lectura sobre una carpeta y en Snowflake una storage integration que apunta a ese rol. Snowflake me da una identidad y un external ID; yo los pongo en la política de confianza del rol. Así, solo esa identidad con esa contraseña compartida puede asumir el rol, y solo ve raw/...",
            },
            "practica": [
                {"en": "How does Snowflake access your S3 bucket without access keys?", "es": "¿Cómo accede Snowflake a tu bucket de S3 sin llaves de acceso?"},
                {"en": "What is the grain of a fact table and why does it matter?", "es": "¿Qué es el grano de una tabla de hechos y por qué importa?"},
                {"en": "What happens if you run the same COPY INTO twice? How does Snowflake avoid loading duplicates?", "es": "¿Qué pasa si ejecutas el mismo COPY INTO dos veces? ¿Cómo evita Snowflake los duplicados?"},
                {"en": "How would you size a virtual warehouse and keep its cost under control?", "es": "¿Cómo dimensionarías un warehouse virtual y mantendrías su costo bajo control?"},
                {"en": "When would you use Snowpipe instead of a scheduled COPY INTO?", "es": "¿Cuándo usarías Snowpipe en vez de un COPY INTO programado?"},
            ],
            "reunion": """En el **oral de cierre (20 min)** vas a:

1. **Mostrar** (3 min): tu hoja de Snowflake con el `COPY INTO` ejecutado dos veces, el modelo estrella y la ficha de decisión; y, al final, el warehouse, el monitor y la integración **ya borrados**.
2. **Responder** (≈ 12 min): preguntas abiertas sobre el acceso sin llaves, el grano, tus mediciones y tu decisión de carga.
3. **Transferir** (≈ 5 min): tu evaluador cambiará una condición (archivos cada hora, cien analistas a la vez, una columna nueva) y te pedirá que rediseñes en voz alta.

**Trae abiertos:** tu ficha de trade-offs, tu ADR y la política de confianza del rol. **No traigas** respuestas memorizadas: trae tus números.""",
        },
    },

    # =========================================================================================
    "evaluador": {
        "resumen": """Misión de modelado y de acceso: el estudiante lleva **los mismos datos de la Misión 01** a un almacén de datos y construye un **modelo estrella** cuyos números **deben coincidir** con los del lago. **Prioriza** tres cosas: (1) el acceso a S3 **sin llaves** y que pueda explicar la relación de confianza, (2) un **grano** declarado y una **conciliación** que cuadra, y (3) una decisión de carga **medida**, con el costo en créditos a la vista.

No exijas un Snowpipe ni un Iceberg funcionando: exige que sepa **cuándo** elegiría cada uno. Antes de la reunión revisa: repositorio, README, ADR, `docs/` y que el warehouse, el monitor y la integración **ya no existan** (≈ 20 min).

**Aviso.** Los comandos de esta misión se escribieron **sin ejecutarlos** en una cuenta real. Si una sentencia falla en la cuenta del estudiante por un cambio de sintaxis o de menú de Snowflake, **no lo penalices**: pídele que lea el mensaje, lo contraste con la documentación y lo explique.""",
        "conceptos_nucleo": [
            {"k": "Storage integration", "nombre": "Acceso a S3 sin llaves (integración + rol + external ID)", "insignia": "🔑 Sin llaves"},
            {"k": "Grain", "nombre": "El grano de la tabla de hechos", "insignia": "🎯 Grano declarado"},
            {"k": "Star schema", "nombre": "Modelo estrella y conciliación contra la fuente", "insignia": "⭐ Estrella conciliada"},
            {"k": "Virtual warehouse", "nombre": "Tamaño del warehouse, auto-suspend y créditos", "insignia": "⚡ Créditos medidos"},
            {"k": "Resource monitor", "nombre": "Freno de costo y teardown", "insignia": "🛑 Freno puesto"},
        ],
        "checklist": [
            {"id": "c1", "item": "Datos de nuevo en S3 con la estructura de la Misión 01", "verificar": "`aws s3 ls --recursive` (o la consola) muestra 5 objetos en `raw/tlc_trips/year=2024/month=0X/`, `raw/taxi_zones/` y `raw/weather/` con los tamaños de la clave.", "rojas": "Estructura distinta que obliga a cambiar el stage; archivos transformados en raw; bucket público.", "pts": 3},
            {"id": "c2", "item": "**Warehouse seguro** y con freno", "verificar": "`SHOW WAREHOUSES` / `SHOW RESOURCE MONITORS` (o la evidencia guardada): XSMALL, `auto_suspend = 60`, monitor con cuota asignado al warehouse y avisos al 50 y 80 %.", "rojas": "Warehouse grande por defecto; sin auto-suspend; sin monitor; monitor creado pero sin asignar.", "pts": 5},
            {"id": "c3", "item": "**Acceso sin llaves** con mínimo privilegio", "verificar": "Pídele leer la política de IAM (solo `GetObject` en `raw/*` y `ListBucket` con condición de prefijo) y la **política de confianza** (principal de Snowflake + external ID). Revisa `STORAGE_ALLOWED_LOCATIONS` y la prueba negativa documentada.", "rojas": "Llaves en el SQL (`CREDENTIALS`) o en el repo; `s3:*` o `Resource: *`; confianza abierta a toda la cuenta de Snowflake sin external ID; integración sin `STORAGE_ALLOWED_LOCATIONS`.", "pts": 8},
            {"id": "c4", "item": "**Carga raw** que cuadra con la fuente y es repetible", "verificar": "Conteos por mes iguales a la clave (2 964 624 · 3 007 526 · 3 582 628); `source_file` y `source_month` poblados; auditoría de NULLs sin columnas vacías; el segundo `COPY` no cargó nada y sabe explicar por qué.", "rojas": "Columna toda NULL por un nombre mal escrito y nadie lo notó; carga duplicada con `FORCE`; no sabe explicar la idempotencia de `COPY`.", "pts": 7},
            {"id": "c5", "item": "**VARIANT + FLATTEN** del clima", "verificar": "Una consulta que da **2184** filas con hora, temperatura y lluvia; sabe qué es `t.index` y por qué usa `GET`.", "rojas": "Aplanó el JSON fuera de Snowflake y descartó el original; resultado con otro número de filas.", "pts": 3},
            {"id": "c6", "item": "**Lectura de errores de COPY**", "verificar": "`docs/errores-copy.md`: mensaje de ABORT, qué aporta `VALIDATION_MODE = RETURN_ERRORS`, resultado de `CONTINUE` y criterio para elegir.", "rojas": "Solo pegó el error sin interpretarlo; usaría `CONTINUE` sin revisar el historial.", "pts": 3},
            {"id": "c7", "item": "**Modelo estrella** con grano y conciliación", "verificar": "Frase de grano clara; dimensiones 265 · 91 · 2184 · 8; `fact_trip` = 9 233 339; `raw = hechos + rechazadas`; 5 conteos de huérfanos en 0; `TRIPS_REJECTED` con la regla incumplida (R1 = 56).", "rojas": "Grano ambiguo o mezclado («un viaje o una hora»); filas borradas sin rastro; no revisó huérfanos porque «Snowflake ya valida las llaves».", "pts": 9},
            {"id": "c8", "item": "Tres **respuestas de negocio** idénticas a las de Athena", "verificar": "Q1 por mes (78 486 550,10 · 79 050 628,33 · 95 891 176,82), Q2 (22,51 % / 22,56 %) y Q3 (Manhattan 18, 17, 19; 25 filas con `RANK`). Q3 también con `QUALIFY`.", "rojas": "Números distintos sin explicación; Q2 con promedio de proporciones; Q3 sin tratar empates.", "pts": 4},
            {"id": "c9", "item": "**Medición, ficha, ADR y documentación**", "verificar": "`docs/tamanos.md` con tiempos propios (1.ª y 2.ª corrida) y créditos estimados con fórmula; ficha de trade-offs con números; ADR con opciones descartadas; README y commits con sentido; `.env` fuera del repo.", "rojas": "Caché de resultados activa sin saberlo (0 s); cifras copiadas de la clave; «MEDIUM es siempre mejor»; ficha vacía; `.env` o ARN con external ID en el repositorio.", "pts": 6},
            {"id": "c10", "item": "**Teardown** verificado", "verificar": "Pídele mostrar `SHOW WAREHOUSES / RESOURCE MONITORS / INTEGRATIONS / DATABASES` sin `DELAB_P02…`, el bucket y el rol/política de IAM eliminados, y la notificación de S3 (si hizo B).", "rojas": "Warehouse vivo o suspendido pero con monitor huérfano; integración y rol de IAM olvidados; nunca miró el consumo.", "pts": 2},
        ],
        "preguntas": [
            {"id": "P2-01", "proyectos": [2], "tipo": "concepto",
             "es": "Snowflake corre en otra cuenta de AWS. Explícame, sin mirar la guía, cómo lee tu bucket sin que le hayas dado ninguna llave. ¿Qué es el external ID y para qué sirve?",
             "en": "Snowflake runs in another AWS account. Explain, without looking at the guide, how it reads your bucket without you giving it any keys. What is the external ID and what is it for?",
             "intencion": "Evalúa comprensión del **acceso entre cuentas con roles**: política de permisos vs política de confianza, quién asume qué y la protección contra el «confused deputy» con el external ID.",
             "anclas": {1: "«Le puse mis credenciales» o «es una configuración de Snowflake»; no distingue las dos partes.", 2: "Sabe que hay un rol y una integración, pero no explica cómo AWS reconoce a Snowflake ni para qué sirve el external ID.", 3: "Explica: la integración genera una identidad de Snowflake y un external ID; la política de **confianza** del rol permite que esa identidad lo asuma si presenta ese ID; la política de **permisos** limita a leer `raw/`. Menciona credenciales temporales.", 4: "Además explica el problema del «confused deputy» (otro cliente de Snowflake no podría hacerse pasar por el suyo), por qué no se reutiliza una integración para otro bucket sin revisar y cómo auditarlo (CloudTrail)."},
             "errores": ["Decir que Snowflake «tiene mis llaves»", "No distinguir política de permisos de política de confianza", "Creer que el external ID es una contraseña de usuario"],
             "repreguntas": ["¿Qué pasa si cambias el ARN del rol y no vuelves a leer `DESC INTEGRATION`?", "¿Qué verías si otro cliente de Snowflake intentara usar tu rol?", "¿Cómo darías acceso a una segunda carpeta?"]},
            {"id": "P2-02", "proyectos": [2], "tipo": "depuracion",
             "es": "Creas el stage y `LIST` responde «Error assuming AWS_ROLE». ¿Qué revisas y en qué orden?",
             "en": "You create the stage and LIST returns “Error assuming AWS_ROLE”. What do you check, and in what order?",
             "intencion": "Evalúa **depuración sistemática** de permisos: sabe en qué lado está el problema y no «abre todo» para que funcione.",
             "anclas": {1: "Rehace todo o da permisos amplios («AdministratorAccess») al rol.", 2: "Sabe que es de permisos, pero revisa al azar o solo la política de permisos.", 3: "Identifica que es la política de **confianza**; compara el IAM user ARN y el external ID de `DESC INTEGRATION` con lo pegado, el ARN del rol en la integración, y considera la propagación de IAM.", 4: "Además usa los registros (CloudTrail) para ver el `AssumeRole` denegado, distingue este error de un `Access Denied` al leer el objeto y documenta el procedimiento."},
             "errores": ["Ampliar la política de permisos cuando el problema es la de confianza", "Copiar el external ID con comillas o espacios"],
             "repreguntas": ["¿Y si el error fuera `Access Denied` al listar?", "¿Cómo lo comprobarías sin Snowflake?"]},
            {"id": "P2-03", "proyectos": [2], "tipo": "diseno",
             "es": "¿Cuál es el grano de tu tabla de hechos? ¿Qué se rompería si mezclaras en la misma tabla viajes y filas por hora?",
             "en": "What is the grain of your fact table? What would break if you mixed trips and hourly rows in the same table?",
             "intencion": "Evalúa el concepto central del modelado dimensional: **el grano** declarado antes de elegir columnas y qué pasa al sumar con granos mezclados.",
             "anclas": {1: "«Es la tabla de viajes»; no puede formular el grano ni explicar para qué sirve.", 2: "Dice «un viaje», pero no relaciona el grano con qué dimensiones y medidas caben ni qué pasa al mezclar.", 3: "Formula «una fila = un viaje que pasó R1–R4», deriva las dimensiones y medidas que caben y explica que mezclar granos duplica o infla sumas (fan-out).", 4: "Además discute alternativas (una tabla agregada por hora/zona como segundo hecho), medidas aditivas vs no aditivas y cómo proteger a un analista de mezclar granos."},
             "errores": ["Confundir grano con granularidad de una dimensión", "Dejar el grano implícito y descubrirlo al ver duplicados"],
             "repreguntas": ["¿Por qué `trip_distance` no se suma igual que `total_amount` al promediar?", "¿Qué granos tendría un segundo hecho de clima?"]},
            {"id": "P2-04", "proyectos": [2], "tipo": "tradeoff",
             "es": "¿Por qué modelaste una estrella en vez de dejar una sola tabla grande con todo? ¿Cuándo no valdría la pena?",
             "en": "Why did you build a star schema instead of keeping one big wide table? When would it not be worth it?",
             "intencion": "Evalúa criterio: **modelar es una decisión**, no un dogma; compara legibilidad, reutilización y costo de mantenimiento.",
             "anclas": {1: "«Porque la guía lo pedía» o «es mejor».", 2: "Menciona que es ordenado, sin ejemplos ni costos.", 3: "Explica que las dimensiones se reutilizan y se corrigen en un lugar, que el analista filtra por atributos con significado y que el hecho queda angosto; reconoce que una tabla ancha es válida para un solo caso de uso pequeño.", 4: "Además razona sobre cambios lentos en dimensiones (SCD), el costo de los `JOIN`, la semántica de negocio compartida y cuándo una tabla ancha pre-unida es mejor para el BI."},
             "errores": ["Pensar que la estrella siempre es más rápida", "Ignorar el costo de mantener las dimensiones"],
             "repreguntas": ["¿Qué pasa si una zona cambia de borough?", "¿Dónde pondrías el nombre del conductor si existiera?"]},
            {"id": "P2-05", "proyectos": [2], "tipo": "concepto",
             "es": "Ejecutas el mismo `COPY INTO` dos veces. ¿Cuántas filas tendrás? ¿Cómo lo sabe Snowflake y qué pasa si usas `FORCE = TRUE`?",
             "en": "You run the same COPY INTO twice. How many rows will you have? How does Snowflake know, and what happens with FORCE = TRUE?",
             "intencion": "Evalúa **idempotencia de la carga** y conocimiento de los metadatos de carga y sus límites.",
             "anclas": {1: "«Se duplican» o «no sé».", 2: "Sabe que no duplica pero no explica por qué; no conoce `FORCE`.", 3: "Explica que Snowflake guarda metadatos de qué archivos ya cargó (por tabla) y los omite; `FORCE = TRUE` los recarga y duplica; sabe que debe verificarlo en el historial.", 4: "Además conoce el límite temporal de esos metadatos (documentado ≈ 64 días), qué pasa con archivos modificados con el mismo nombre, y propone idempotencia por mes (borrar por `source_month` y recargar) para reprocesos."},
             "errores": ["Creer que la idempotencia depende del contenido de las filas", "Usar `FORCE` «para asegurarse»"],
             "repreguntas": ["¿Y si el archivo de marzo se reemplaza con el mismo nombre?", "¿Qué usarías para reprocesar un mes?"]},
            {"id": "P2-06", "proyectos": [2], "tipo": "depuracion",
             "es": "Tu COPY termina bien, pero una columna salió toda NULL. ¿Qué pasó y cómo lo habrías detectado antes?",
             "en": "Your COPY finished fine, but one column came out all NULL. What happened and how could you have caught it earlier?",
             "intencion": "Evalúa el hábito de **auditar cargas**: schema-on-read con nombres de campo distingue mayúsculas y falla en silencio.",
             "anclas": {1: "«Un bug de Snowflake».", 2: "Sabe que el nombre estaba mal pero lo descubrió por casualidad.", 3: "Explica que `$1:Nombre` distingue mayúsculas y devuelve NULL si no existe; lo detecta con una auditoría de no nulos por columna y con `INFER_SCHEMA`.", 4: "Además propone controles automáticos (tests de conteo por columna, esquema esperado, `MATCH_BY_COLUMN_NAME`, alerta si cambia el porcentaje de nulos)."},
             "errores": ["Revisar solo el número de filas cargadas"],
             "repreguntas": ["¿Cómo automatizarías esa auditoría?", "¿Qué cambia con `MATCH_BY_COLUMN_NAME`?"]},
            {"id": "P2-07", "proyectos": [2], "tipo": "tradeoff",
             "es": "Guardaste el JSON del clima entero en una columna VARIANT. ¿Qué ganas y qué pagas frente a aplanarlo antes de cargar?",
             "en": "You stored the weather JSON whole in a VARIANT column. What do you gain and what do you pay compared with flattening before loading?",
             "intencion": "Evalúa **ELT y schema-on-read**: flexibilidad frente a costo de consulta y disciplina de tipos.",
             "anclas": {1: "«Es más fácil».", 2: "Menciona que se conserva el original, sin hablar del costo ni de los tipos.", 3: "Explica que el original queda intacto y el esquema se aplica al leer, y que se paga en cómputo por consulta y en cuidar los tipos; sabe que `FLATTEN` convierte listas en filas.", 4: "Además discute cuándo materializar columnas tipadas, cómo evolucionar con cambios de esquema y los límites de tamaño de un VARIANT."},
             "errores": ["Pensar que VARIANT no se puede consultar con SQL normal"],
             "repreguntas": ["¿Qué pasa si el proveedor añade una variable nueva al JSON?", "¿Cuándo materializarías `dim_hour`?"]},
            {"id": "P2-08", "proyectos": [2], "tipo": "escenario",
             "es": "Tu jefe dice: «pongamos el warehouse en LARGE, así todo va más rápido». ¿Qué le contestas y cómo lo demuestras?",
             "en": "Your boss says: “let's set the warehouse to LARGE so everything runs faster”. What do you answer and how do you prove it?",
             "intencion": "Evalúa **FinOps de cómputo**: costo = créditos/hora × tiempo, mínimo de 60 s, caché, auto-suspend y medición.",
             "anclas": {1: "«Sí, más grande es más rápido».", 2: "Sabe que cuesta más por hora, pero no sabe medir ni usa números.", 3: "Responde con sus mediciones: créditos/hora de cada tamaño, tiempos por consulta y créditos estimados; explica el mínimo de 60 s, la caché fría vs tibia y que pequeñas consultas no escalan linealmente.", 4: "Además propone dimensionar por carga de trabajo (warehouses separados), usar monitores con avisos, y revisar `WAREHOUSE_METERING_HISTORY` con su retraso."},
             "errores": ["Comparar con la caché de resultados activa", "Olvidar volver a XSMALL"],
             "repreguntas": ["¿Cuándo sí valdría LARGE?", "¿Qué pasa con la concurrencia de cincuenta analistas?"]},
            {"id": "P2-09", "proyectos": [2], "tipo": "conducta",
             "es": "¿Qué te protege de una factura sorpresa en Snowflake? Enséñame cómo lo configuraste y qué NO cubre.",
             "en": "What protects you from a surprise Snowflake bill? Show me how you set it up and what it does NOT cover.",
             "intencion": "Mide **disciplina operativa**: auto-suspend, resource monitor y sus límites (no protege consumo sin servidor ni cuando la prueba termina).",
             "anclas": {1: "«Es una prueba gratis».", 2: "Sabe que hay un monitor, pero no lo asignó, o no sabe qué hace al 100 %.", 3: "Muestra auto-suspend 60 s, un monitor asignado con avisos y suspensión, y explica que solo controla warehouses asignados.", 4: "Además menciona el consumo sin servidor (Snowpipe, tareas serverless) que no pasa por ese monitor, el fin de la prueba, y alertas de presupuesto en AWS para el lado de S3."},
             "errores": ["Crear el monitor pero no asignarlo", "Creer que el monitor cubre todo el gasto de la cuenta"],
             "repreguntas": ["¿Qué hace `SUSPEND` frente a `SUSPEND_IMMEDIATE`?", "¿Quién recibe los avisos?"]},
            {"id": "P2-10", "proyectos": [2], "tipo": "tradeoff",
             "es": "Llegan archivos nuevos cada hora. ¿Elegirías COPY INTO programado, Snowpipe o leer Iceberg sin mover datos? Defiéndelo con tus mediciones.",
             "en": "New files arrive every hour. Would you choose scheduled COPY INTO, Snowpipe or reading Iceberg without moving data? Defend it with your measurements.",
             "intencion": "Evalúa la **decisión de carga** con trade-offs reales: latencia, costo, piezas y quién escribe los datos.",
             "anclas": {1: "«Snowpipe porque es tiempo real».", 2: "Compara en general, sin números propios.", 3: "Usa sus números (latencia del pipe, costo mínimo de una carga programada, piezas mantenidas) y concluye con criterio y condiciones para cambiar.", 4: "Además considera el volumen de archivos pequeños, la idempotencia, el reproceso, el dueño de los datos y propone una arquitectura híbrida."},
             "errores": ["Elegir por moda", "No considerar muchos archivos pequeños"],
             "repreguntas": ["¿Cambia si llega un archivo por minuto?", "¿Qué harías para reprocesar un mes?"]},
            {"id": "P2-11", "proyectos": [2], "tipo": "diseno",
             "es": "Tu `fact_trip` y tu tabla de rechazadas, ¿cómo comprobaste que no perdiste ni inventaste filas? ¿Y qué pasa con una llave huérfana?",
             "en": "Your fact_trip and rejected tables: how did you check you neither lost nor invented rows? And what happens with an orphan key?",
             "intencion": "Evalúa la **conciliación** y el manejo de integridad referencial cuando la plataforma no la impone.",
             "anclas": {1: "«Conté las filas y se veían bien».", 2: "Compara solo con la fuente, sin explicar la relación entre capas ni los huérfanos.", 3: "Demuestra `raw = hechos + rechazadas`, los conteos por mes contra la Misión 01 y las consultas de huérfanos; sabe que Snowflake no impone las llaves foráneas y qué hace un `JOIN` interno con un huérfano.", 4: "Además propone automatizar la conciliación, umbrales de alerta para el porcentaje rechazado y un manejo explícito de miembros desconocidos (como la fila -1)."},
             "errores": ["Asumir que Snowflake impone las llaves foráneas", "Borrar las filas malas sin rastro"],
             "repreguntas": ["¿Qué harías si el porcentaje rechazado se triplica?", "¿Quién decide si una fila rechazada se arregla o se descarta?"]},
            {"id": "P2-12", "proyectos": [2], "tipo": "tradeoff",
             "es": "Hiciste lo mismo en Athena y en Snowflake. ¿Cuándo elegirías cada uno? Habla de cómo se paga cada uno.",
             "en": "You did the same work in Athena and in Snowflake. When would you choose each? Talk about how each is billed.",
             "intencion": "Evalúa el contraste entre **cobro por bytes escaneados** y **cobro por tiempo de cómputo**, y entre lago y almacén.",
             "anclas": {1: "«Snowflake es mejor».", 2: "Menciona que uno es serverless y otro no, sin conectar el modelo de costo.", 3: "Explica que Athena cobra por datos escaneados y Snowflake por tiempo de warehouse (con mínimo de 60 s); da un caso para cada uno (consultas esporádicas vs cargas frecuentes con muchos usuarios).", 4: "Además discute concurrencia, gobierno, formatos abiertos (Iceberg) para no depender de un solo motor y cómo medir con una carga real antes de migrar."},
             "errores": ["Decir que uno es «gratis» cuando no se usa", "Comparar sin la misma consulta y los mismos datos"],
             "repreguntas": ["¿Qué pasa con cincuenta analistas a las 9:00?", "¿Cómo evitarías quedar atado a un motor?"]},
            {"id": "P2-13", "proyectos": [2], "tipo": "conducta",
             "es": "¿Cómo sabes que no queda nada vivo en Snowflake ni en AWS? Enséñamelo, y cuéntame qué pasa cuando termine tu prueba.",
             "en": "How do you know nothing is left alive in Snowflake or AWS? Show me, and tell me what happens when your trial ends.",
             "intencion": "Mide **teardown con verificación** y la conciencia de los relojes (fin de la prueba).",
             "anclas": {1: "«Lo borré todo».", 2: "Borró la base pero dejó el warehouse, el monitor o el rol de IAM.", 3: "Muestra `SHOW` vacíos para warehouse, monitor, integración y base, y el rol y bucket borrados; sabe que la prueba dura 30 días y revisa el consumo al día siguiente.", 4: "Además automatiza la verificación, usa etiquetas para atribuir costos y planifica qué exportar antes de que la cuenta se suspenda."},
             "errores": ["Olvidar la integración y el rol de IAM", "Creer que suspender es lo mismo que borrar"],
             "repreguntas": ["¿Qué sigue cobrando si dejas el warehouse suspendido?", "¿Y el almacenamiento de las tablas?"]},
        ],
        "cartas": [
            {"titulo": "Mismo nombre, datos corregidos", "giro": "La TLC corrige marzo y vuelve a publicar el archivo **con el mismo nombre**.", "pregunta": "¿Qué hace tu `COPY INTO`? ¿Cómo evitas duplicar o perder datos de marzo?", "buscar": "Metadatos de carga (nombre y ETag; confirmar en la doc vigente), duplicados, borrar por `source_month` y recargar, `FORCE` con cuidado, idempotencia por mes."},
            {"titulo": "Columna nueva", "giro": "Desde 2025 los archivos de la TLC traen una columna nueva (`cbd_congestion_fee`).", "pregunta": "¿Qué pasa hoy con tu `COPY` con transformación? ¿Cómo te enteras antes que un analista?", "buscar": "Una transformación por posición ignora la columna en silencio; `INFER_SCHEMA`, `MATCH_BY_COLUMN_NAME`, evolución de esquema, contrato de datos y alertas."},
            {"titulo": "Las llaves por correo", "giro": "Un compañero te manda por correo una llave de AWS para «que el stage funcione más rápido».", "pregunta": "¿Qué le contestas y qué le muestras de tu solución?", "buscar": "No usar llaves estáticas, storage integration + rol + external ID, credenciales temporales, mínimo privilegio, rotación."},
            {"titulo": "LARGE por si acaso", "giro": "Dirección pide dejar el warehouse en LARGE «para que nadie espere».", "pregunta": "¿Cuánto cuesta un mes así y qué haces?", "buscar": "8 créditos/hora, auto-suspend, medir por consulta, mínimo de 60 s, warehouses separados por carga, monitor con tope."},
            {"titulo": "Cincuenta analistas a las 9:00", "giro": "Llegan todos a la vez y las consultas hacen cola.", "pregunta": "¿Qué cambias y qué cuesta?", "buscar": "Concurrencia, warehouses separados por equipo, multi-cluster (según edición), resultado en caché, costo de tener más cómputo encendido."},
            {"titulo": "Se acabó la prueba", "giro": "Pasan 30 días y la cuenta se suspende en medio de una entrega.", "pregunta": "¿Qué pierdes, qué conservas y cómo lo habrías previsto?", "buscar": "Fechas de caducidad anotadas, exportar o reproducir desde S3 y el repo, costo por uso después de la prueba, teardown y evidencias guardadas."},
            {"titulo": "El dashboard no cuadra con el lago", "giro": "Un dashboard sobre Snowflake muestra un total distinto al de Athena.", "pregunta": "¿Cómo lo investigas paso a paso?", "buscar": "Conciliar conteos por capa, reglas R1–R4, huérfanos, zona horaria del clima, tolerancia de decimales, tablas rechazadas."},
        ],
        "clave": [
            {"titulo": "Cifras reutilizadas de la Misión 01 (mismas fuentes; verificadas el 2026-12-14)", "md": """- **Tamaños en S3:** enero 49 961 641 B · febrero 50 349 284 B · marzo 60 078 280 B · zonas 12 331 B · clima ≈ 62 KB.
- **Filas raw:** 2 964 624 · 3 007 526 · 3 582 628 (suma **9 554 778**).
- **R1 fuera de mes:** 18 · 15 · 23 (**56**). **R2:** 56 · 7 · 117. **R3:** 35 504 · 36 080 · 44 311. **R4:** 60 371 · 68 225 · 87 168.
- **Filas limpias:** 2 872 077 · 2 906 442 · 3 454 820 (suma **9 233 339**; rechazadas **321 439** = 3,4 %).
- **Nulos de `passenger_count`:** 140 162 · 185 610 · 426 190 (suma **751 962**) → `COUNT(passenger_count)` = **8 802 816**.
- **Clima:** `America/New_York`, `utc_offset_seconds = -18000` y **2 184** horas."""},
            {"titulo": "Cifras del modelo estrella (derivadas de las anteriores, no medidas en Snowflake)", "md": """- `dim_zone` **265** · `dim_date` **91** · `dim_hour` **2 184** · `dim_payment` **8**.
- `fact_trip` **9 233 339** (2 872 077 · 2 906 442 · 3 454 820). `trips_rejected` **321 439**. `raw = hechos + rechazadas`.
- `trips_rejected` por **primera** regla incumplida: R1 = **56**; las demás cifras dependen del orden de los `CASE` (no coinciden con los conteos independientes de la Misión 01: una fila puede incumplir varias reglas).
- **Huérfanos:** 0 en las cinco comprobaciones (la suma de Q1 por borough ya cuadra con el total, lo que implica que todas las zonas existen)."""},
            {"titulo": "Q1 · ingresos por borough y mes (mismos números que Misión 01)", "md": """- Bronx: 208 398,87 · 213 535,39 · 328 420,99
- Brooklyn: 740 123,11 · 807 834,79 · 1 286 654,70
- EWR: 4 860,04 · 5 319,94 · 7 540,96
- **Manhattan:** 58 583 728,87 · 60 599 924,91 · 72 282 322,03
- N/A: 57 586,14 · 43 092,26 · 63 868,90
- **Queens:** 18 625 369,72 · 17 125 910,70 · 21 610 100,80
- Staten Island: 2 822,95 · 2 390,08 · 3 669,56
- Unknown: 263 660,40 · 252 620,26 · 308 598,88

Tolerancia: ±0,01 por diferencias de redondeo del punto flotante."""},
            {"titulo": "Q2 y Q3 (mismos números que Misión 01)", "md": """- **Q2:** sin lluvia **5 914 148** viajes · **22,51 %**; con lluvia **1 282 243** · **22,56 %**. Promedio simple de proporciones (trampa): 25,42 % / 26,38 %.
- **Q3 (`rank`, 25 filas):** Manhattan 18 h (612 674), 17 h (578 170), 19 h (534 010) · Queens 16 h, 19 h, 15 h · Brooklyn 8, 7, 9 · Bronx 7, 8, 9 · EWR con empate (16 h; 15 h y 18 h con 19) · Staten Island con empate (15 h, 13 h, y 4 h y 23 h con 12). `row_number` → 24 filas; `dense_rank` → 26.
- **Nota del reloj:** las etiquetas de hora del clima van **una hora atrás** durante el horario de verano (hallazgo de la Misión 01). Si el estudiante lo menciona al explicar `dim_hour`, es un plus."""},
            {"titulo": "Créditos y costos (DOCUMENTADOS o ESTIMADOS, no medidos)", "md": """- Créditos por hora: XSMALL 1 · SMALL 2 · MEDIUM 4 · LARGE 8. Facturación por segundo con **mínimo de 60 s** al encender. Un mes de LARGE encendido ≈ 8 × 730 = **5 840 créditos** (orden de magnitud para la carta «LARGE por si acaso»).
- Estimación de una carga o consulta: `créditos/hora × segundos / 3600`.
- Snowpipe: del orden de 0,06 créditos por cada 1 000 archivos más cómputo sin servidor (confirma en la doc).
- La vista `WAREHOUSE_METERING_HISTORY` de `ACCOUNT_USAGE` llega con retraso (horas); es normal que el estudiante tenga que volver al día siguiente.
- Presupuesto de la misión: **≈ 1–3 créditos** (estimación; la prueba trae un saldo gratis cuya cantidad depende de la cuenta)."""},
            {"titulo": "Rangos ORIENTATIVOS · NO medidos (úsalos solo para detectar valores absurdos; no puntúes con ellos)", "md": """- `COPY INTO` de los 3 meses en XSMALL: de decenas de segundos a pocos minutos. Cada consulta M1–M3 sobre `fact_trip`: de menos de un segundo a pocos segundos.
- Pasar de XSMALL a MEDIUM en consultas de pocos segundos: la mejora suele ser **mucho menor que 4×**, así que el costo por consulta sube. M4 (duplicados exactos) es la más pesada y la candidata a mostrar ganancia.
- Snowpipe: latencia típica de ≈ 1 minuto, a veces más.
- Particiones: M2 (solo marzo) puede escanear **menos** particiones que M1 porque los datos entraron ordenados por archivo (Enero, Febrero, Marzo); no es una poda garantizada ni perfecta. Un estudiante que lo explique con matices merece el 4."""},
            {"titulo": "Trampas conocidas de esta misión", "md": """- **Política de confianza** sin actualizar, ARN o external ID mal copiados (espacios, comillas). La propagación de IAM puede tardar unos segundos.
- **`$1:Nombre` distingue mayúsculas** y devuelve NULL en silencio (por ejemplo, `PULocationID`, `RatecodeID`, `Airport_fee`). Sin auditoría de no nulos, no se nota.
- **Mismo nombre de archivo corregido:** la idempotencia de `COPY` se basa en metadatos de carga; confirma en la documentación vigente cómo trata un archivo modificado y el límite de ≈ 64 días.
- **`VALIDATION_MODE` no admite `COPY` con transformación**; por eso el ejercicio de errores usa un CSV sin transformación.
- **`FORCE = TRUE`** duplica filas.
- **Caché de resultados activa:** la segunda corrida da 0 s y la comparación es inválida (`USE_CACHED_RESULT = FALSE`).
- **No volver a XSMALL** tras la prueba con MEDIUM.
- **`RESOURCE MONITOR` sin asignar al warehouse** no frena nada; y no cubre el cómputo sin servidor (Snowpipe).
- **Huérfanos:** Snowflake no impone las llaves foráneas; un `JOIN` interno los descarta sin avisar.
- **Sintaxis sin ejecutar:** si una sentencia falla por cambios de la plataforma, vale la lectura del error + la documentación."""},
        ],
        "soluciones": [
            {"titulo": "Acceso a S3 desde Snowflake", "d": "- **Storage integration + rol IAM + external ID** (referencia).\n- Un **stage con credenciales** (`CREDENTIALS = (…)`) funciona, pero guarda llaves estáticas: **no es válido** para este programa.\n- **Roles separados** para leer y para exportar: válido y mejor.\n- Una **política con `Resource: *`** o `s3:*`: no es mínimo privilegio."},
            {"titulo": "Grano y modelo", "d": "- **Un viaje por fila** (referencia): permite Q1, Q2 y Q3.\n- Hecho **agregado por zona y hora**: válido para dashboards, pero pierde detalle (Q2 por viaje no sale igual).\n- **Una tabla ancha** con todo: válida si la declara y justifica; la estrella es la referencia por reutilización.\n- `dim_hour` con el clima como atributos: válido; un segundo hecho de clima es la alternativa «purista»."},
            {"titulo": "Carga", "d": "- **A · `COPY INTO` programado**: referencia para archivos periódicos. **B · Snowpipe**: cuando importa la latencia y los archivos no son demasiados. **C · Iceberg externo**: cuando varios motores comparten una sola copia.\n- `INFER_SCHEMA ... USING TEMPLATE` y `MATCH_BY_COLUMN_NAME` son atajos válidos, con la advertencia de los nombres en mayúsculas y comillas.\n- Cargar con **`INSERT` fila a fila**: no es válido a esta escala."},
            {"titulo": "Dimensionar el warehouse", "d": "- **XSMALL con auto-suspend** para cargas pequeñas y desarrollo (referencia).\n- Subir de tamaño **solo si** la medición muestra una mejora que compense los créditos.\n- **Warehouses separados** por carga de trabajo (carga vs BI) y un monitor por cada uno: válido y recomendable."},
        ],
        "referencia": [
            {"archivo": "policy_snowflake_read.json", "lang": "json", "code": POLICY},
            {"archivo": "trust_policy.json", "lang": "json", "code": TRUST},
            {"archivo": "seed_sin_m01.sh", "lang": "bash", "code": SEED},
            {"archivo": "sql/01_warehouse_monitor.sql", "lang": "sql", "code": SQL_WH},
            {"archivo": "sql/02a_integration.sql", "lang": "sql", "code": SQL_INT},
            {"archivo": "sql/02b_stage.sql", "lang": "sql", "code": SQL_STAGE},
            {"archivo": "sql/03b_create_raw_trips.sql", "lang": "sql", "code": SQL_RAW_DDL},
            {"archivo": "sql/03c_copy_trips.sql (solución)", "lang": "sql", "code": SQL_COPY},
            {"archivo": "sql/03d_checks.sql", "lang": "sql", "code": SQL_CHECKS},
            {"archivo": "sql/04c_flatten.sql (solución)", "lang": "sql", "code": SQL_FLATTEN},
            {"archivo": "sql/05_copy_errors.sql", "lang": "sql", "code": SQL_ERR},
            {"archivo": "sql/06_dims.sql (solución)", "lang": "sql", "code": SQL_DIMS},
            {"archivo": "sql/07_fact.sql (solución)", "lang": "sql", "code": SQL_FACT},
            {"archivo": "sql/08_business.sql (solución)", "lang": "sql", "code": SQL_BIZ},
            {"archivo": "sql/09_measure.sql", "lang": "sql", "code": SQL_MEASURE},
            {"archivo": "sql/10_task.sql", "lang": "sql", "code": SQL_TASK},
            {"archivo": "sql/11_snowpipe.sql", "lang": "sql", "code": SQL_PIPE},
            {"archivo": "sql/12_iceberg_sketch.sql", "lang": "sql", "code": SQL_ICE},
            {"archivo": "sql/13_teardown.sql", "lang": "sql", "code": SQL_TEAR},
        ],
        "pistas": [
            "Empieza con: «explícame cómo Snowflake lee tu bucket sin llaves». Pídele **abrir la política de confianza** y señalar el external ID y quién es el principal.",
            "Pídele ver el **mismo `COPY INTO` ejecutado dos veces** y el historial. Pregunta qué pasaría con `FORCE = TRUE` y con un archivo corregido con el mismo nombre.",
            "Que formule el **grano** en voz alta y que demuestre `raw = hechos + rechazadas` en pantalla. Pídele una consulta de huérfanos y que explique por qué hace falta.",
            "Compara sus **tiempos y créditos** con los rangos orientativos de la clave (no son verdad absoluta): si son idénticos entre tamaños o dan 0 s, probablemente dejó activa la caché de resultados.",
            "No aceptes «Snowpipe porque es tiempo real»: pide **una situación donde gane el COPY programado** y otra donde gane Iceberg.",
            "Para el teardown, pide `SHOW WAREHOUSES / RESOURCE MONITORS / INTEGRATIONS / DATABASES` sin `DELAB_P02`, y en AWS el bucket, el rol y la política eliminados.",
            "Carta recomendada para cerrar: **Mismo nombre, datos corregidos** (une idempotencia, metadatos de carga y reprocesos). Si hizo Snowpipe: **Cincuenta analistas a las 9:00** o **LARGE por si acaso**.",
        ],
    },
}
