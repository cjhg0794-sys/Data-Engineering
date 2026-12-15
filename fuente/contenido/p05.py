# -*- coding: utf-8 -*-
"""Misión 05 · Jefe 1 · E-commerce batch de punta a punta (integra las Misiones 01–04)."""
from pathlib import Path

REF = Path(__file__).resolve().parent.parent / "referencia" / "p05"


def ref(rel):
    return (REF / rel).read_text(encoding="utf-8").rstrip("\n")


def _hueco(texto, viejo, nuevo):
    assert viejo in texto, f"p05: no encuentro «{viejo[:40]}» para convertirlo en hueco"
    return texto.replace(viejo, nuevo)


# ---------------------------------------------------------------------------- código de referencia (el estudiante ve esqueletos)
INGEST_SKEL = ref("ingest_ecommerce_skeleton.py")
QUALITY_SKEL = ref("quality_skeleton.py")
POLARS_SKEL = ref("transform_polars_skeleton.py")
DAG_SKEL = ref("dags/ecommerce_semanal_skeleton.py")
REPORT = ref("report.py")
ATHENA_RUN = ref("transform_athena.py")
SNOW_RUN = ref("transform_snowflake.py")
ATHENA_SETUP = ref("sql/athena/01_setup.sql")
SNOW_SETUP = ref("sql/snowflake/01_setup.sql")
POLICY_BASE = ref("policy_base.json")
POLICY_ATHENA = ref("policy_athena.json")

_a = ref("sql/athena/02_daily.sql")
_a = _hueco(_a, "quantity * unit_price_cents AS revenue_cents", "___ AS revenue_cents")
_a = _hueco(_a, "sum(CASE WHEN f.status IN ('paid', 'shipped') THEN f.quantity ELSE 0 END) AS units", "___ AS units")
_a = _hueco(_a, "sum(CASE WHEN f.status IN ('paid', 'shipped') THEN f.revenue_cents ELSE 0 END) AS revenue_cents", "___ AS revenue_cents")
ATHENA_DAILY_SKEL = _a

_s = ref("sql/snowflake/02_daily.sql")
_s = _hueco(_s, "$1:quantity::NUMBER * $1:unit_price_cents::NUMBER,", "___,")
_s = _hueco(_s, "SUM(IFF(f.status IN ('paid', 'shipped'), f.quantity, 0)) AS units,", "___ AS units,")
_s = _hueco(_s, "SUM(IFF(f.status IN ('paid', 'shipped'), f.revenue_cents, 0)) AS revenue_cents,", "___ AS revenue_cents,")
SNOW_DAILY_SKEL = _s

SOLO_PARA_COMPARAR = {
    "athena_daily": ref("sql/athena/02_daily.sql"),
    "snow_daily": ref("sql/snowflake/02_daily.sql"),
}


# ---------------------------------------------------------------------------- flujo de Git que se repite en cada pieza
def rama(nombre):
    return (f"cd ~/de-lab\ngit switch main && git pull\ngit switch -c {nombre}      # una rama por pieza: nunca trabajes sobre main")


def abrir_pr(nombre, commit, titulo):
    return ("cd ~/de-lab\n"
            "git add misiones/p05 && git status          # revisa la lista: nada de .env, data/ ni archivos de datos\n"
            f"git commit -m \"{commit}\"\n"
            f"git push -u origin {nombre}\n"
            f"gh pr create --base main --title \"{titulo}\" --body-file .github/pull_request_template.md\n"
            "gh pr edit --add-reviewer USUARIO_EVALUADOR           # cambia por el usuario de GitHub de tu evaluador")


MEZCLAR_PR = ("cd ~/de-lab\n"
              "gh pr merge --squash --delete-branch      # «squash»: todos los commits de la rama quedan en uno solo en main\n"
              "git switch main && git pull")


# ---------------------------------------------------------------------------- plantillas de documentos
ENV_P05 = r'''DELAB_BUCKET=TU-BUCKET
AWS_PROFILE=delab-p05
DELAB_ECOM_DIR=data/raw
DELAB_START=2024-01-01
DELAB_API=http://127.0.0.1:8000
DELAB_OUT_DIR=data/out
DELAB_UMBRAL=0.05
DELAB_TRANSFORM=transform_polars.py'''

DISENO_MD = r'''# Diseño · Pipeline semanal de e-commerce
- **Autor/a:** … · **Fecha:** AAAA-MM-DD · **Estado:** borrador

## 1. Qué problema resuelve y para quién
(El reporte que recibe el negocio cada mañana: quién lo lee y qué decisión toma con él.)

## 2. Diagrama
(Foto o dibujo: fuentes → ingesta → raw → puerta de calidad → curated / cuarentena → motor de transformación → mart → reporte,
y quién lo orquesta.)

## 3. Contratos de datos
(Una tabla por fuente: columnas, tipo y reglas. Parte de la tabla de la guía y ajústala.)

## 4. Política de calidad
| Problema | Qué hago | Por qué |
|---|---|---|
| Faltan columnas o el archivo llega vacío | … | … |
| Una fila rota (nulo, duplicado, fecha imposible…) | … | … |
| Demasiadas filas rotas en un lote (umbral) | … | … |

## 5. SLA
(¿A qué hora debe estar listo el reporte? ¿Cuánto retraso acepta el negocio? ¿Cómo lo mido?)

## 6. Capas
| Capa | Qué guarda | Quién la lee |
|---|---|---|
| raw | … | … |
| curated | … | … |
| mart | … | … |

## 7. Riesgos
(Las 5 cosas que con más probabilidad fallarán, cómo me enteraría y qué haría.)

## 8. Costos y teardown
(Qué servicios uso, cuánto espero gastar y cómo lo borro.)

## 9. Plan de ramas y Pull Requests
(Qué rama y qué PR por cada pieza.)'''

ADR_MD = r'''# ADR-001 · ¿Dónde transformamos?
- **Estado:** propuesta → aceptada · **Fecha:** AAAA-MM-DD

## Contexto
(Qué se transforma, cada cuánto, con qué volumen, quién opera el pipeline y qué restricciones de costo hay.)

## Opciones consideradas
- **A · Athena (CTAS / Iceberg sobre S3).** …
- **B · Snowflake (ELT en SQL).** …
- **C · Python (Polars o pandas) antes de cargar.** …

## Decisión
Elijo **X** porque …  (al final de la misión, apóyate en tus números: tiempo, costo, pasos para reprocesar un día)

## Consecuencias
- (+) …
- (−) …

## Cuándo la revisaría
Cambiaría a **Y** si …  (volumen, equipo, latencia, nuevo consumidor)'''

CONTRATOS_MD = r'''# Contratos de datos
## Pedidos (CSV semanal · orders_part_NN.csv)
| Columna | Tipo | Regla |
|---|---|---|
| order_id | texto | no nulo · único |
| customer_id | texto | no nulo · existe en clientes |
| product_id | texto | no nulo · existe en el catálogo |
| order_ts | fecha-hora ISO `AAAA-MM-DDTHH:MM:SS` | legible y dentro de la semana del lote (el formato `DD/MM/AAAA HH:MM` se corrige) |
| quantity | entero | ≥ 1 |
| unit_price | decimal | > 0 |
| amount | decimal | > 0 y = quantity × unit_price |
| status | texto | paid · shipped · cancelled · refunded (con mayúsculas o espacios se corrige) |

## Clientes (API JSON paginada) y Catálogo (Parquet)
(Complétalos igual: columnas, tipo, regla, y qué haces si se incumple.)'''

RUNBOOK_MD = r'''# Runbook · ecommerce_semanal
**Dueño/a:** … · **Cómo me avisan:** alertas.log (en una empresa: Slack o guardia) · **Última revisión:** AAAA-MM-DD

## 1. ¿Está sano? (tres comprobaciones, 2 minutos)
1. …
2. …
3. …

## 2. Incidentes conocidos
### 2.1 Credenciales de AWS vencidas
- **Síntoma:** …
- **Cómo lo confirmo:** …
- **Cómo lo arreglo:** …
- **Cómo reproceso:** …

### 2.2 La API de clientes no responde
### 2.3 El lote fue rechazado por calidad
### 2.4 Las cuentas del reporte no cuadran
### 2.5 El esquema de un archivo cambió

## 3. Reprocesar un día (comandos exactos)
…

## 4. Cuándo escalar y a quién
…

## 5. Cómo mido el SLA
…'''

PR_TEMPLATE = r'''## Qué cambia
(Una o dos frases.)

## Por qué
(El problema que resuelve o la decisión del diseño que implementa.)

## Cómo lo probé
(Comandos que ejecuté y qué vi. Pega la salida importante.)

## Riesgos y cómo se revierte
(¿Qué podría salir mal? ¿Cómo vuelvo atrás?)

## Lista de revisión
- [ ] Correr dos veces no duplica nada
- [ ] No hay secretos, datos ni archivos de `data/` en el diff
- [ ] Los mensajes de commit siguen *Conventional Commits*
- [ ] Actualicé docs y runbook si cambió algo operativo'''

INVENTARIO_MD = r'''# Inventario de lo que traigo
- Versión de Airflow (de la Misión 03): …
- Comando EXACTO con el que arranco Airflow (Misión 03): …
- Ruta de mi Data Factory (Misión 04): ~/de-lab/factory/delab_factory.py (¿existe? ¿instalé pyarrow?)
- Semilla y parámetros con los que generé los datos de esta misión: …'''

# ---------------------------------------------------------------------------- pistas (3 niveles)
H_YA_ESTA = r'''**TODO 1 (`ya_esta`).** Es la misma pregunta de la Misión 01: ¿existe el objeto y es el mismo contenido? `head_object` pide solo los metadatos.''', \
    r'''Un **404** significa «no existe» y entonces devuelves `False`. Un **403** significa «no tengo permiso»: no es lo mismo, déjalo subir (`raise`). Si existe, compara `head["Metadata"]["source-sha256"]` con `sha`.''', \
    r'''```python archivo
try:
    head = s3.head_object(Bucket=BUCKET, Key=key)
except ClientError as e:
    if e.response["Error"]["Code"] in ("404", "NoSuchKey", "NotFound"):
        return False
    raise
return head.get("Metadata", {}).get("source-sha256") == sha
```'''

H_PUT = r'''**TODO 2 (`subir_si_cambio`).** ¿Cómo guardas la huella para poder compararla mañana? S3 deja guardar pares nombre-valor junto al objeto: *metadatos*.''', \
    r'''`s3.put_object(Bucket=..., Key=..., Body=..., Metadata={...})`. Las claves de metadatos van en minúscula y sin espacios: usa `source-sha256`.''', \
    r'''```python archivo
s3.put_object(Bucket=BUCKET, Key=key, Body=data, Metadata={"source-sha256": sha})
```'''

H_PAGINAS = r'''**TODO 3 (`traer_clientes`).** La API te dice **cuántas páginas hay** (`pages`) en cada respuesta. Tu bucle pide `customers_page_001.json`, `002`… hasta la última.''', \
    r'''`while pagina <= total_paginas:` pide `f"{API}/customers_page_{pagina:03d}.json"` (`http.get(..., timeout=(5, 30))`), llama a `raise_for_status()`, lee `cuerpo = r.json()`, actualiza `total_paginas = cuerpo["pages"]` y recorre `cuerpo["data"]`. No olvides sumar 1 a `pagina`.''', \
    r'''```python archivo
while pagina <= total_paginas:
    r = http.get(f"{API}/customers_page_{pagina:03d}.json", timeout=(5, 30))
    r.raise_for_status()
    cuerpo = r.json()
    total_paginas = cuerpo["pages"]
    for item in cuerpo["data"]:
        lineas.append(json.dumps(item, ensure_ascii=False, sort_keys=True))
    pagina += 1
    paginas += 1
    if paginas > MAX_PAGINAS:
        raise RuntimeError("la API anuncia demasiadas páginas: ¿`pages` mal calculado?")
```'''

H_REPETIDO = r'''**TODO 1 (`repetido`).** Cada fila tiene un número de posición `_i`. Un duplicado es una fila cuya posición es **mayor** que la menor posición de su grupo.''', \
    r'''`pl.col("_i").min().over(c)` calcula, para cada fila, la posición mínima dentro de las filas con el mismo valor de `c`. Compárala con `pl.col("_i")`.''', \
    r'''```python archivo
return pl.col("_i") > pl.col("_i").min().over(c)
```'''

H_MOTIVO = r'''**TODO 2 (`separar`).** Quieres una columna `_motivo` con el nombre de la **primera** regla que incumple la fila. `pl.when(mala).then(pl.lit(nombre))` devuelve el nombre si se cumple y **nulo** si no.''', \
    r'''`pl.coalesce([...])` toma, para cada fila, el primer valor que no sea nulo de una lista de expresiones. Haz una expresión `when/then` por regla, en el orden de la lista.''', \
    r'''```python archivo
df = df.with_columns(
    pl.coalesce([pl.when(mala).then(pl.lit(nombre)) for nombre, mala in reglas]).alias("_motivo")
)
```'''

H_REGLAS = r'''**TODO 3 (dos reglas del importe).** `_a` es el importe como número (nulo si era texto como «N/A» o «12.50 USD»), `_q` la cantidad y `_p` el precio unitario. Una regla es la condición **mala**.''', \
    r'''`importe_invalido`: nulo **o** menor o igual que 0. `importe_no_cuadra`: compara en **centavos enteros** (los decimales con coma flotante engañan): `importe × 100` redondeado frente a `cantidad × (precio × 100 redondeado)`.''', \
    r'''```python archivo
("importe_invalido", pl.col("_a").is_null() | (pl.col("_a") <= 0)),
("importe_no_cuadra", (pl.col("_a") * 100).round(0) != pl.col("_q") * (pl.col("_p") * 100).round(0)),
```'''

H_UMBRAL = r'''**TODO 4 (umbral).** Una fila mala se aparta; **muchas** filas malas son una señal de que la fuente se rompió. ¿Qué fracción tolerarías?''', \
    r'''Calcula `t["filas_cuarentena"] / t["filas_entrada"]` y compárala con `UMBRAL`. Agrega un texto que diga **qué tabla** y **qué porcentaje**.''', \
    r'''```python archivo
elif t["filas_cuarentena"] / t["filas_entrada"] > UMBRAL:
    pct = t["filas_cuarentena"] / t["filas_entrada"]
    informe["motivo_rechazo"].append(f"{nombre}: {pct:.1%} de filas en cuarentena (umbral {UMBRAL:.0%})")
```'''

H_POLARS = r'''**TODO 1 y 2.** `with_columns` añade columnas; `join(otra, on="llave", how="left")` une dos tablas conservando **todos** los pedidos aunque falte el producto o el cliente (un cliente apartado a cuarentena no debe borrar sus pedidos). Después, `fill_null("desconocido")`.''', \
    r'''**TODO 3.** `group_by("a", "b", "c").agg(...)` calcula por grupo. Para sumar **solo** algunas filas: `pl.when(condicion).then(columna).otherwise(0).sum()`. Para contar filas con un estado: `(pl.col("status") == "refunded").sum()`.''', \
    r'''```python archivo
hechos = pedidos.with_columns((pl.col("quantity") * pl.col("unit_price_cents")).alias("revenue_cents"))
unido = (hechos.join(productos.select("product_id", "category"), on="product_id", how="left")
               .join(clientes.select("customer_id", "country"), on="customer_id", how="left")
               .with_columns(pl.col("category").fill_null("desconocido"), pl.col("country").fill_null("desconocido")))
gana = pl.col("status").is_in(CON_INGRESO)
mart = unido.group_by("order_date", "category", "country").agg(
    pl.len().alias("orders"),
    pl.when(gana).then(pl.col("quantity")).otherwise(0).sum().alias("units"),
    pl.when(gana).then(pl.col("revenue_cents")).otherwise(0).sum().alias("revenue_cents"),
    (pl.col("status") == "refunded").sum().alias("refunded_orders"),
    (pl.col("status") == "cancelled").sum().alias("cancelled_orders"),
)
```'''

H_ATHENA_SQL = r'''**Los tres `___`.** Ingreso de un pedido = cantidad × precio unitario (en centavos). Para el mart, `units` e `ingreso` cuentan **solo** pedidos `paid` o `shipped`; el resto de las filas sí cuenta en `orders`.''', \
    r'''Para sumar solo algunas filas: `sum(CASE WHEN condicion THEN valor ELSE 0 END)`. La condición es `f.status IN ('paid', 'shipped')`.''', \
    r'''```sql athena
quantity * unit_price_cents AS revenue_cents
sum(CASE WHEN f.status IN ('paid', 'shipped') THEN f.quantity ELSE 0 END) AS units
sum(CASE WHEN f.status IN ('paid', 'shipped') THEN f.revenue_cents ELSE 0 END) AS revenue_cents
```'''

H_SNOW_SQL = r'''**Los tres `___`.** Mismo razonamiento que en el mart de cualquier motor: ingreso = cantidad × precio unitario en centavos, y solo `paid` y `shipped` suman a `units` e ingreso.''', \
    r'''En Snowflake, `IFF(condicion, valor_si, valor_no)` es la forma corta de un `CASE`. Dentro de `SUM(...)` sirve para sumar solo algunas filas.''', \
    r'''```sql snowflake
$1:quantity::NUMBER * $1:unit_price_cents::NUMBER,
SUM(IFF(f.status IN ('paid', 'shipped'), f.quantity, 0)) AS units,
SUM(IFF(f.status IN ('paid', 'shipped'), f.revenue_cents, 0)) AS revenue_cents,
```'''

H_DAG = r'''**TODO 2 (`default_args`).** Son valores por defecto para **todas** las tareas del DAG. Los de reintentos y el *callback* de fallo caben aquí.''', \
    r'''Claves: `retries`, `retry_delay` (un `timedelta`) y `on_failure_callback` (la función `avisar`, sin paréntesis).''', \
    r'''```python archivo
default_args={"retries": 2, "retry_delay": timedelta(minutes=1), "on_failure_callback": avisar},
```
**TODO 3:** `reportar(transformar(calidad(ingestar("{{ ds }}"))))`'''

H_AVISAR = r'''**TODO 1 (`avisar`).** Airflow llama a esta función cuando una tarea **agota sus reintentos** y le pasa un diccionario `context`. Tú solo tienes que escribir una línea en un archivo.''', \
    r'''`open(ALERTAS, "a", encoding="utf-8")` abre el archivo para **añadir** al final. `ti.dag_id`, `ti.task_id`, `context.get("run_id")` y `context.get("exception")` dicen qué falló.''', \
    r'''```python archivo
linea = (f"{datetime.now().isoformat(timespec='seconds')} FALLÓ {ti.dag_id}.{ti.task_id} "
         f"run={context.get('run_id')} error={context.get('exception')}\n")
with open(ALERTAS, "a", encoding="utf-8") as f:
    f.write(linea)
```'''

H_SLA = r'''**SLA.** Es una promesa medible: «el reporte del día D está listo antes de las HH:MM del día D+1 en el 95 % de los días».''', \
    r'''Para poder medirla necesitas un **evento con hora**: la fecha de modificación del reporte en S3 sirve. ¿Contra qué lo comparas?''', \
    r'''Ejemplo: «El reporte de ayer está en `reports/` antes de las 07:00 (hora del DAG) y, si no, el runbook dice a quién avisar». Escribe el tuyo con **tu** horario y **tu** criterio de éxito.'''

# ---------------------------------------------------------------------------- el paquete
PROYECTO = {
    "id": "p05",
    "estudiante": {
        "meta": {
            "verificado": "2026-12-14 (contra la documentación oficial; sin ejecutar)",
            "versiones": [
                ["Datos", "Sintéticos: los genera la Data Factory de la Misión 04 (`~/de-lab/factory/delab_factory.py`, necesita `pyarrow`). Aquí no se descarga ningún archivo."],
                ["Python / uv", "3.11+ · `uv` 0.9+ · `requests`, `boto3` y `polars` (últimas estables). `snowflake-connector-python` solo si eliges la opción B"],
                ["Airflow", "3.x: el mismo que instalaste en la Misión 03 (`from airflow.sdk import dag, task`)"],
                ["Athena (opción A)", "Motor versión 3 · tablas Iceberg v2 · proyección de particiones"],
                ["Snowflake (opción B)", "Tu cuenta de prueba de la Misión 02 · warehouse XSMALL con auto-suspend de 60 s"],
                ["Git / GitHub CLI", "Git 2.x · `gh` 2.x (`gh pr create`, `gh pr merge`)"],
                ["Región AWS", "us-east-1 (N. Virginia)"],
            ],
        },
        "ticket": {
            "de": "Marta Salinas · Operaciones, TiendaViva (e-commerce)",
            "texto": """Cada lunes me pregunto lo mismo: **¿cuánto vendimos la semana pasada y por qué?** Hoy alguien baja tres archivos a mano y arma una hoja de cálculo: pedidos (CSV), clientes (los saca otro equipo por una API) y el catálogo de productos (Parquet).

Quiero un **reporte confiable** de las ventas, día por día y con el lote de cada lunes, que se genere solo, que me avise si algo falla y que pueda **explicar de dónde sale cada número**. Y antes de que construyas nada, **enséñame tu diseño**.""",
        },
        "aprender": [
            "Diseñar antes de construir: contratos de datos, SLA y [[Medallion architecture|capas]]",
            "Integrar [[S3]], un motor SQL o Python, y [[Apache Airflow|Airflow]] en un solo [[Data pipeline|pipeline]]",
            "Calidad, cuarentena, [[Reconciliation|reconciliación]], alertas y [[Runbook|runbook]]",
            "Git en equipo: [[Branch|ramas]], [[Pull Request|Pull Requests]], [[Merge conflict|conflictos]] ([[Merge vs rebase|merge vs rebase]]) y [[Conventional commits|commits convencionales]]",
            "Documentar decisiones con un [[ADR]]",
        ],
        "practicar": [
            "Dibujar y defender el diseño antes de construir",
            "El ciclo de Git en equipo: rama, commits claros, Pull Request y revisión",
            "Conectar las piezas de la temporada (S3, motor SQL, Airflow, calidad) sin copiar y pegar",
            "Escribir un runbook que otra persona pueda seguir de madrugada",
        ],
        "radar": ["ELT", "Medallion architecture", "Data pipeline", "Pull Request", "Code review", "Runbook", "ADR", "SLA", "Branch", "Merge conflict", "Merge vs rebase", "Conventional commits"],
        "arquitectura": {
            "title": "Arquitectura de TiendaViva",
            "nodes": [
                {"id": "ord", "label": "Pedidos", "sub": "CSV semanal", "kind": "src", "col": 0, "row": 0},
                {"id": "cus", "label": "API de clientes", "sub": "JSON paginado", "kind": "src", "col": 0, "row": 1},
                {"id": "prd", "label": "Catálogo", "sub": "Parquet", "kind": "src", "col": 0, "row": 2},
                {"id": "air", "label": "Airflow", "sub": "ecommerce_semanal", "kind": "ops", "col": 1, "row": 0},
                {"id": "ing", "label": "ingest_ecommerce.py", "sub": "reintentos + idempotencia", "kind": "proc", "col": 1, "row": 1},
                {"id": "iam", "label": "Rol IAM", "sub": "mínimo privilegio", "kind": "sec", "col": 1, "row": 2},
                {"id": "raw", "label": "S3 · raw/", "sub": "tal como llega", "kind": "store", "col": 2, "row": 1},
                {"id": "qg", "label": "Puerta de calidad", "sub": "contrato + umbral", "kind": "proc", "col": 3, "row": 1},
                {"id": "qua", "label": "S3 · quarantine/", "sub": "filas rechazadas", "kind": "store", "col": 3, "row": 2},
                {"id": "cur", "label": "S3 · curated/", "sub": "validado y tipado", "kind": "store", "col": 4, "row": 1},
                {"id": "eng", "label": "Tu motor", "sub": "Athena · Snowflake · Python", "kind": "proc", "col": 4, "row": 0},
                {"id": "mrt", "label": "Mart + reporte", "sub": "reporte.md en S3", "kind": "serve", "col": 4, "row": 2},
            ],
            "edges": [["ord", "ing"], ["cus", "ing", "HTTP paginado"], ["prd", "ing"], ["iam", "ing", "assume role"], ["air", "ing", "orquesta"], ["ing", "raw", "sube"],
                      ["raw", "qg", "lee"], ["qg", "cur", "filas válidas"], ["qg", "qua", "filas malas"], ["cur", "eng"], ["eng", "mrt", "mart"]],
        },
        "datos": [
            {"nombre": "Datos sintéticos de e-commerce (los genera tu Data Factory)", "url": "", "nota": "No se descarga nada: pedidos, clientes y productos los produce **tu** Data Factory de la Misión 04, con defectos controlados y un manifiesto con la respuesta correcta."},
        ],
        "preguntate": [
            "¿Qué pasa si el pipeline corre **dos veces** el mismo día? ¿Y si lo reproceso un mes entero?",
            "¿Qué fila es «mala»: la decides tú, el contrato o el negocio? ¿Qué haces con ella y cómo dejas rastro?",
            "Si mañana llega una columna **renombrada**, ¿quién se entera primero: el pipeline o el dashboard?",
            "¿Cómo sé que el número del reporte es correcto, sin confiar en el mismo código que lo calculó?",
            "¿Qué decide el **SLA**: la hora del reporte, el retraso aceptable o quién se despierta?",
            "A las 3 a.m. falla algo y tú no estás: ¿qué necesita saber la persona que lo atiende?",
            "¿Por qué una rama y un Pull Request por pieza en vez de un solo commit grande?",
            "Si los pedidos fueran **100 veces más**, ¿qué parte de tu diseño se rompe primero?",
        ],
        "misiones": [
            # ===================================================================== 0
            {"id": "arranque", "fase": "0 · Arranca y diseña", "titulo": "Arranque de sesión y carpeta de la misión", "tiempo": "10 min", "bloques": [
                {"t": "txt", "md": "Esta misión **junta todo lo de la Temporada 1**: la ingesta idempotente (M01), un motor SQL (M02), Airflow (M03) y tu Data Factory con su calidad (M04). Cada sesión empieza igual que antes: en **la terminal de tu computador**, nunca en *CloudShell*."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Cada vez que te sientes a trabajar", "code": "cd ~/de-lab\naws sso login --profile admin     # se abre el navegador: confirma el inicio de sesión\nexport AWS_PROFILE=admin          # esta terminal usará el perfil admin (se olvida al cerrarla)\naws sts get-caller-identity       # debe mostrar tu cuenta; si falla, repite el login"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Solo la primera vez: la carpeta de esta misión", "code": "cd ~/de-lab\ngit switch main && git pull       # parte de un main al día\nmkdir -p misiones/p05/docs misiones/p05/dags misiones/p05/sql/athena misiones/p05/sql/snowflake\ncd misiones/p05                   # desde aquí trabajas toda la misión (salvo que un bloque diga otra cosa)"},
                {"t": "warn", "md": "**Requisitos.** Necesitas tu **Data Factory de la Misión 04** (es la que genera los datos) y **Airflow funcionando** como en la Misión 03. La opción B (Snowflake) además pide tu cuenta de la Misión 02. En **Windows**, Airflow corre dentro de **WSL2**, como lo viste en la Misión 03: ahí abre también esta carpeta."},
                {"t": "tarea", "md": "Crea `docs/inventario.md` (en `misiones/p05/`, con VS Code) y completa lo que traes de las misiones anteriores. Lo vas a necesitar más de una vez.", "lang": "markdown", "donde": "archivo", "titulo": "docs/inventario.md", "code": INVENTARIO_MD},
                {"t": "check", "md": "`get-caller-identity` imprime tu cuenta, la carpeta `misiones/p05/` existe con `docs/`, `dags/` y `sql/`, y tu inventario tiene los cuatro datos."},
            ]},
            {"id": "diseno", "fase": "0 · Arranca y diseña", "titulo": "Diseña antes de construir", "tiempo": "100 min", "bloques": [
                {"t": "txt", "md": "En una misión **jefe** el diseño pesa más que el código: un buen diseño se defiende en una conversación y evita semanas de rehacer. Lo escribirás **antes** de crear un solo recurso, y lo discutirás con tu evaluador en el *checkpoint* del siguiente paso."},
                {"t": "txt", "md": "Cada fuente tiene un [[Data contract|contrato de datos]]: un acuerdo escrito de qué columnas llegan, de qué tipo y bajo qué reglas. Parte de esta propuesta (los nombres que **debe** producir tu Data Factory) y ajústala:"},
                {"t": "tabla", "cols": ["Fuente", "Cómo llega", "Columnas", "Reglas del contrato"], "filas": [
                    ["Pedidos", "CSV semanal con encabezado (`orders_part_NN.csv`)", "`order_id`, `customer_id`, `product_id`, `order_ts`, `quantity`, `unit_price`, `amount`, `status`", "`order_id` único · `quantity` ≥ 1 · `unit_price` > 0 · `amount` > 0 y = `quantity` × `unit_price` · `order_ts` = `AAAA-MM-DDTHH:MM:SS` dentro de la semana del lote · `status` ∈ paid, shipped, cancelled, refunded · cliente y producto existen"],
                    ["Clientes", "API JSON paginada (`customers_page_NNN.json` con `page`, `pages`, `data`)", "`customer_id`, `name`, `email`, `country`, `signup_date`", "`customer_id` único · `email` con `@` · `country` de 2 letras mayúsculas · `signup_date` = `AAAA-MM-DD` · el correo no pasa a curated en claro ([[PII]])"],
                    ["Catálogo", "Parquet", "`product_id`, `name`, `category`, `list_price`", "`product_id` único · `category` no nula · `list_price` > 0"],
                ]},
                {"t": "nota", "titulo": "Reglas del negocio que ya fijó Marta", "md": "El **ingreso** cuenta solo pedidos `paid` y `shipped`; los `refunded` y `cancelled` se reportan **aparte**. El dinero se guarda en **centavos enteros** (evita errores de decimales). Una fila = un pedido de un producto. Son los nombres de la Data Factory de la Misión 04: no los cambies, los scripts de la guía los esperan."},
                {"t": "tarea", "md": "Crea `docs/diseno.md` con la plantilla (nueve secciones) y complétala. **Dibuja** el diagrama a mano si quieres: una foto sirve. Y crea `docs/contratos.md` con tus tres contratos.", "lang": "markdown", "donde": "archivo", "titulo": "docs/diseno.md (plantilla)", "code": DISENO_MD},
                {"t": "code", "lang": "markdown", "donde": "archivo", "titulo": "docs/contratos.md (punto de partida)", "code": CONTRATOS_MD},
                {"t": "hint", "niveles": list(H_SLA)},
                {"t": "tarea", "md": "Redacta el **ADR-001**: ¿dónde vas a transformar? Escoge **una** opción con razones **antes** de medir (al final de la misión confirmarás o corregirás con tus números). **A** Athena sobre S3 · **B** Snowflake (ELT en SQL) · **C** Python (Polars o pandas) antes de cargar. Solo construirás la que elijas.", "lang": "markdown", "donde": "archivo", "titulo": "docs/adr-001-donde-transformar.md", "code": ADR_MD},
                {"t": "cost", "md": "Cada opción tiene su costo: **A** cobra por datos escaneados (centavos con datos tan pequeños), **B** por tiempo de cómputo encendido y **C** no cobra nada extra más allá de S3. En los tres, tu presupuesto de la Sala te avisa, pero **no apaga nada**."},
                {"t": "ask", "md": "De todo tu diseño, ¿qué parte es **la más frágil**? ¿Qué harías para enterarte **antes** que Marta?"},
            ]},
            {"id": "checkpoint", "fase": "0 · Arranca y diseña", "titulo": "Checkpoint de diseño con tu evaluador", "tiempo": "40 min", "bloques": [
                {"t": "warn", "md": "🛑 **Aquí te detienes.** No crees recursos ni escribas código del pipeline hasta que tu evaluador te dé **luz verde por escrito** en el Pull Request de diseño. Corregir un dibujo cuesta minutos; corregir un pipeline construido sobre un mal diseño, días."},
                {"t": "txt", "md": "Un [[Pull Request]] (PR) es una propuesta de cambio que otra persona revisa **antes** de que entre a `main`. Es como entregar un borrador a una colega para que lo comente antes de imprimirlo. Aquí propones **tu diseño**."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "1 · Rama y commit del diseño", "code": "cd ~/de-lab\ngit switch main && git pull\ngit switch -c docs/diseno          # una rama por pieza: nunca trabajes sobre main\ngit add misiones/p05/docs && git status\ngit commit -m \"docs: propone el diseño del pipeline de e-commerce\"\ngit push -u origin docs/diseno"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "2 · Abre el Pull Request y pide revisión", "code": "gh pr create --base main --title \"docs: diseño del pipeline semanal de e-commerce\" --body \"Diseño, contratos, política de calidad, SLA y ADR-001 borrador. Pido luz verde antes de construir.\"\ngh pr edit --add-reviewer USUARIO_EVALUADOR     # cambia por el usuario de GitHub de tu evaluador\ngh pr view --web                                # abre el PR en el navegador"},
                {"t": "consola", "donde": "github", "titulo": "Lo que verá tu evaluador (y tú después)", "pasos": [
                    "En el PR, pestaña **Files changed**: ahí se ven tus documentos línea por línea.",
                    "Quien revisa pasa el cursor sobre una línea, pulsa el **+** azul y escribe un comentario; al terminar usa **Review changes → Comment** o **Approve**.",
                    "Tú respondes en cada comentario y haces **nuevos commits en la misma rama**: el PR se actualiza solo.",
                ]},
                {"t": "tarea", "md": "**Reunión de diseño (20–25 min).** Presenta tu diagrama, tus contratos, tu política de calidad, tu SLA y tu ADR borrador. Tu evaluador hará preguntas y te pedirá cambios. Aplica los cambios con commits en la misma rama y espera el **comentario de luz verde** (o la aprobación) en el PR."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "3 · Solo con luz verde: mézclalo", "code": "gh pr merge --squash --delete-branch      # «squash»: todos los commits de la rama quedan en uno solo en main\ngit switch main && git pull"},
                {"t": "check", "md": "En GitHub el PR de diseño aparece como **Merged**, con el comentario de luz verde de tu evaluador, y `main` aún **no** tiene código del pipeline."},
                {"t": "ask", "md": "¿Qué te pidió cambiar tu evaluador? ¿Qué parte del diseño **no habías pensado** y ahora cambia lo que vas a construir?"},
            ]},
            # ===================================================================== 1
            {"id": "git-equipo", "fase": "1 · Equipo, cimientos y datos", "titulo": "Git en equipo: conflictos, merge y rebase", "tiempo": "60 min", "bloques": [
                {"t": "txt", "md": "Cuando dos personas cambian **la misma línea**, Git no adivina: te pide decidir (un [[Merge conflict|conflicto de merge]]). Es como dos editores corrigiendo la misma frase de un libro. Lo practicarás ahora, a propósito y sin riesgo, **todo en local** y en ramas de práctica que luego borras."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Preparación: una rama «practica» que hace de main (no se sube a GitHub)", "code": r'''cd ~/de-lab
git switch main && git pull
git switch -c practica
printf '# Estado del pipeline\nFrecuencia: semanal\nDueño: equipo de datos\n' > misiones/p05/docs/conflicto.md
git add misiones/p05/docs/conflicto.md
git commit -m "docs: añade el estado del pipeline"'''},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Ronda 1 · dos ramas cambian la MISMA línea", "code": r'''git switch -c feat/frecuencia-horaria
printf '# Estado del pipeline\nFrecuencia: cada hora\nDueño: equipo de datos\n' > misiones/p05/docs/conflicto.md
git commit -am "feat: pasa la frecuencia a cada hora"

git switch practica
git switch -c feat/frecuencia-semanal
printf '# Estado del pipeline\nFrecuencia: semanal\nDueño: equipo de datos\n' > misiones/p05/docs/conflicto.md
git commit -am "feat: pasa la frecuencia a semanal"

git switch practica
git merge feat/frecuencia-horaria     # sin problema: practica avanza «en línea recta» (fast-forward)
git merge feat/frecuencia-semanal     # ¡CONFLICTO! Git se detiene y te lo dice'''},
                {"t": "code", "lang": "text", "donde": "salida", "titulo": "Lo que verás", "code": "Auto-merging misiones/p05/docs/conflicto.md\nCONFLICT (content): Merge conflict in misiones/p05/docs/conflicto.md\nAutomatic merge failed; fix conflicts and then commit the result."},
                {"t": "txt", "md": "Abre `misiones/p05/docs/conflicto.md` en VS Code. Git dejó **marcas** (`<<<<<<<`, `=======`, `>>>>>>>`) con las dos versiones de la línea en disputa. Resolver es decidir el texto final y **borrar las marcas**. VS Code ofrece botones *Accept Current / Incoming / Both*; hoy escribe el texto tú."},
                {"t": "code", "lang": "text", "donde": "archivo", "titulo": "Deja el archivo exactamente así (sin marcas)", "code": "# Estado del pipeline\nFrecuencia: cada hora (con resumen semanal)\nDueño: equipo de datos"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Cierra el merge", "code": "git add misiones/p05/docs/conflicto.md\ngit commit --no-edit                  # acepta el mensaje que propone Git\ngit log --oneline --graph --all       # ¿ves la «burbuja» del merge?"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Ronda 2 · lo mismo, pero con rebase", "code": r'''git switch -c feat/dueno-a
printf '# Estado del pipeline\nFrecuencia: cada hora (con resumen semanal)\nDueño: Ana\n' > misiones/p05/docs/conflicto.md
git commit -am "docs: asigna a Ana como dueña"

git switch practica
git switch -c feat/dueno-b
printf '# Estado del pipeline\nFrecuencia: cada hora (con resumen semanal)\nDueño: Luis\n' > misiones/p05/docs/conflicto.md
git commit -am "docs: asigna a Luis como dueño"

git switch practica
git merge feat/dueno-a                # avanza en línea recta
git switch feat/dueno-b
git rebase practica                   # «reaplica mi commit encima de lo nuevo»: ¡CONFLICTO!'''},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Resuelve y continúa (deja «Dueño: Ana y Luis»)", "code": "# 1) edita el archivo: quita las marcas y deja la línea  Dueño: Ana y Luis\ngit add misiones/p05/docs/conflicto.md\nGIT_EDITOR=true git rebase --continue   # GIT_EDITOR=true evita que se abra un editor\ngit switch practica\ngit merge feat/dueno-b                  # avanza en línea recta\ngit log --oneline --graph --all         # ¿la historia ahora es una sola línea?"},
                {"t": "warn", "md": "**Nunca hagas rebase de commits que otras personas ya descargaron**: reescribe la historia y les rompe sus ramas. Rebase es para limpiar **tu rama local** antes de compartirla; *merge* es lo seguro para ramas compartidas."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Limpieza: nada de esto debe quedar", "code": "git switch main\ngit branch -D practica feat/frecuencia-horaria feat/frecuencia-semanal feat/dueno-a feat/dueno-b\ngit status                            # limpio. Nada se subió a GitHub."},
                {"t": "tarea", "md": "Tu equipo usará una **plantilla de Pull Request**. Crea esta rama, el archivo y el PR (trivial: puedes mezclarlo tú mismo). Los commits siguen la convención `tipo: descripción` ([[Conventional commits]]): `feat` (algo nuevo), `fix` (arreglo), `docs`, `chore`.", "lang": "markdown", "donde": "archivo", "titulo": ".github/pull_request_template.md (en la raíz de de-lab)", "code": PR_TEMPLATE},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Sube la plantilla con su propio PR", "code": "cd ~/de-lab\ngit switch -c chore/plantilla-pr\ngit add .github/pull_request_template.md\ngit commit -m \"chore: añade la plantilla de Pull Request\"\ngit push -u origin chore/plantilla-pr\ngh pr create --base main --title \"chore: plantilla de Pull Request\" --body \"Plantilla para las próximas piezas.\"\ngh pr merge --squash --delete-branch\ngit switch main && git pull"},
                {"t": "check", "md": "Resolviste dos conflictos, **viste la diferencia** entre la historia con burbuja (merge) y la línea recta (rebase), y `main` ya tiene la plantilla de PR."},
                {"t": "ask", "md": "¿Cuándo preferirías **merge** y cuándo **rebase**? ¿Por qué el *squash* de un PR hace que `main` se lea como un libro, y qué pierdes?"},
            ]},
            {"id": "cimientos", "fase": "1 · Equipo, cimientos y datos", "titulo": "Bucket, rol de mínimo privilegio y entorno", "tiempo": "40 min", "bloques": [
                {"t": "txt", "md": "Repites lo esencial de la Misión 01, con un bucket **nuevo** (así el teardown no toca nada anterior) y un rol que solo escribe en las capas de esta misión. Decide los **prefijos** ahora, porque los permisos los nombran: `raw/`, `curated/`, `quarantine/`, `mart/` y `reports/`."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Al empezar: tu rama", "code": rama("feat/cimientos")},
                {"t": "consola", "donde": "aws", "titulo": "Crear el bucket (S3 → Create bucket)", "pasos": [
                    "Región **us-east-1**. Tipo **General purpose**. Nombre: `delab-p05-<tus-iniciales>-<4 números>` (minúsculas). Anótalo: es tu `TU-BUCKET`.",
                    "**ACLs disabled**. **Block all public access**: las 4 casillas marcadas. **Versioning**: *Disable*. **Encryption**: *SSE-S3*.",
                    "**Tags**: `project=delab` y `pipeline=p05`. **Create bucket**.",
                    "En *Management → Create lifecycle rule*: `abortar-subidas-incompletas`, todos los objetos, **Delete incomplete multipart uploads** a 1 día.",
                ]},
                {"t": "consola", "donde": "aws", "titulo": "Política y rol (IAM → Policies / Roles → Create)", "pasos": [
                    "**Policies → Create policy → JSON**: pega la política de abajo y reemplaza `TU-BUCKET`. Nombre `delab-p05-pipeline-policy`.",
                    "**Roles → Create role → AWS account → This account**: adjunta esa política. Nombre `delab-p05-pipeline-role`. Copia su **ARN**.",
                ]},
                {"t": "code", "lang": "json", "donde": "aws", "titulo": "delab-p05-pipeline-policy (solo S3; la opción A la ampliará más adelante)", "code": POLICY_BASE},
                {"t": "code", "lang": "ini", "donde": "archivo", "titulo": "Añade AL FINAL de ~/.aws/config (con tu número de cuenta)", "code": "[profile delab-p05]\nrole_arn = arn:aws:iam::TU_CUENTA:role/delab-p05-pipeline-role\nsource_profile = admin\nregion = us-east-1"},
                {"t": "txt", "md": "Ahora el **entorno** del proyecto. `.env` guarda las [[Environment variable|variables]] de la misión (ya está en tu `.gitignore`). `uv` crea el [[Virtual environment|entorno virtual]] con lo que necesitas."},
                {"t": "tarea", "md": "Crea `misiones/p05/.env` (cambia `TU-BUCKET`). Luego ejecuta los comandos de abajo.", "lang": "text", "donde": "archivo", "titulo": "misiones/p05/.env", "code": ENV_P05},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Proyecto, dependencias y primera prueba", "code": "cd ~/de-lab/misiones/p05\nuv init --bare\nuv add requests boto3 polars pyarrow\nmkdir -p data/raw data/out\nprintf '\\n# Misión 05\\nalertas.log\\n' >> ~/de-lab/.gitignore     # el log de alertas no se sube\nset -a; source .env; set +a          # carga las variables en esta terminal\naws sts get-caller-identity           # debe mostrar assumed-role/delab-p05-pipeline-role"},
                {"t": "tarea", "md": "Intenta tres cosas que tu rol **no** debería poder hacer y anota los mensajes de error en `docs/iam.md`: (1) listar todos los buckets de la cuenta, (2) escribir en un prefijo que no existe en la política, (3) borrar el bucket. Cambia `TU-BUCKET`.", "lang": "bash", "donde": "local", "titulo": "Tres pruebas negativas (todas deben fallar con AccessDenied)", "code": "aws s3 ls                                                              # (1)\naws s3api put-object --bucket TU-BUCKET --key otra-carpeta/x.txt      # (2)\naws s3 rb s3://TU-BUCKET                                                # (3)"},
                {"t": "check", "md": "`get-caller-identity` muestra `assumed-role/delab-p05-pipeline-role` y las tres pruebas dan **AccessDenied**. Si alguna *funciona*, tu política es demasiado amplia."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Guarda tu avance (PR)", "code": abrir_pr("feat/cimientos", "chore: añade el entorno y los permisos de la misión 05", "chore: entorno y permisos de la misión 05")},
                {"t": "ask", "md": "¿Por qué el rol de esta misión no puede borrar objetos? ¿Qué cambia en tu idempotencia por no poder borrar?"},
            ]},
            {"id": "factory", "fase": "1 · Equipo, cimientos y datos", "titulo": "Genera los datos con tu Data Factory y sírvelos como «API»", "tiempo": "60 min", "bloques": [
                {"t": "txt", "md": "Usarás la **Data Factory que construiste en la Misión 04**: ya trae un generador con la semilla fija y 18 defectos controlados. Genera **4 semanas** de pedidos (un archivo por semana, que serán tus **4 lotes**). La **última semana** trae un cambio de esquema (`schema_drift`): ese lote roto probará que tu pipeline **se niega** a publicar basura."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Genera los datos (exactamente esta invocación)", "code": "cd ~/de-lab/misiones/p05\nuv run python ../../factory/delab_factory.py generate --out data/raw --seed 42 --orders 8000 --customers 1000 --products 100 --start 2024-01-01 --days 28 --defects all --rate 0.003"},
                {"t": "code", "lang": "text", "donde": "salida", "titulo": "Lo que debe quedar dentro de misiones/p05/data/raw/", "code": "data/raw/\n├── MANIFEST.json                  ← la RESPUESTA CORRECTA (qué defectos, cuántos y en qué filas)\n├── orders/\n│   ├── orders_part_01.csv         ← semana del 2024-01-01 (lote 1)\n│   ├── orders_part_02.csv         ← 2024-01-08\n│   ├── orders_part_03.csv         ← 2024-01-15\n│   └── orders_part_04.csv         ← 2024-01-22  (con schema_drift: el lote roto)\n├── customers/customers_page_001.json … 002.json   ← la «API» paginada (500 por página)\n└── products/products.parquet"},
                {"t": "txt", "md": "Los clientes ya vienen **paginados** como una API real ([[Pagination|paginación]]): cada archivo trae `page`, `pages` y `data`. Los servirás con el servidor web que trae Python para que tu ingesta los pida por HTTP, con reintentos, como haría con una API de verdad. **Los pedidos y el catálogo** los leerás de los archivos locales."},
                {"t": "tarea", "md": "Abre `data/raw/MANIFEST.json` en VS Code y busca estas secciones: `params` (con qué parámetros se generó), `expected.orders` (filas recibidas, filas esperadas en curated, `quarantine_by_reason`, `fixed` e importe esperado), `expected.customers`, `expected.products` y `defects` (los **identificadores** exactos de las filas defectuosas). Es tu hoja de respuestas: la usarás para comprobar tu calidad."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "En una SEGUNDA terminal: levanta la «API» (déjala abierta)", "code": "cd ~/de-lab/misiones/p05\nuv run python -m http.server 8000 --bind 127.0.0.1 --directory data/raw/customers"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "En la primera terminal: pruébala", "code": "curl -s http://127.0.0.1:8000/customers_page_001.json | jq '{page, pages, total, en_esta_pagina: (.data | length)}'"},
                {"t": "check", "md": "Ves `page: 1`, `pages: 2` (con 1000 clientes y 500 por página), `total` con los clientes del archivo (más los duplicados que añadió la Data Factory) y 500 en esta página."},
                {"t": "warn", "md": "Si dice *Address already in use*, algo más usa el puerto 8000: ciérralo. Si `curl` no conecta, la segunda terminal no sigue abierta. **Esta «API» debe estar encendida** cada vez que corra la ingesta: más adelante verás qué pasa cuando no lo está."},
                {"t": "tarea", "md": "Resume el manifiesto en `docs/manifiesto-resumen.md`: filas totales de pedidos, y cuántas filas hay de **cada tipo de defecto** (`defects.<nombre>.count`) y cuáles son las 4 partes. Nota que el manifiesto cuenta **todo el conjunto** (las 4 semanas): tu calidad trabaja **por lote**, así que sumarás los lotes."},
                {"t": "ask", "md": "Simulamos la API con archivos servidos. ¿Qué problemas **reales** de una API no estás probando (autenticación, límites de uso, cambios de formato, lentitud)? ¿Cuáles tocan tu diseño?"},
            ]},
            # ===================================================================== 2
            {"id": "ingesta", "fase": "2 · Ingesta y calidad", "titulo": "Ingesta idempotente a S3 raw/", "tiempo": "90 min", "bloques": [
                {"t": "txt", "md": "Mismo principio de la Misión 01: correrlo dos veces deja el bucket **igual**. Hoy hay tres fuentes (CSV, API paginada y Parquet) y la huella es el [[Idempotency|hash]] del contenido. `raw/` guarda lo que llegó, **sin limpiarlo**, particionado por día (`dt=AAAA-MM-DD`)."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Al empezar: tu rama", "code": rama("feat/ingesta")},
                {"t": "tarea", "md": "Guarda el esqueleto como `ingest_ecommerce.py` (en `misiones/p05/`) y **completa los 3 TODO**. Los reintentos con *backoff* ([[Exponential backoff]]) ya vienen puestos: léelos.", "lang": "python", "donde": "archivo", "titulo": "ingest_ecommerce.py (esqueleto)", "code": INGEST_SKEL},
                {"t": "hint", "niveles": list(H_YA_ESTA)},
                {"t": "hint", "niveles": list(H_PUT)},
                {"t": "hint", "niveles": list(H_PAGINAS)},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Primero en seco, luego de verdad, luego otra vez", "code": "cd ~/de-lab/misiones/p05\nset -a; source .env; set +a\nuv run python ingest_ecommerce.py --date 2024-01-01 --dry-run\nuv run python ingest_ecommerce.py --date 2024-01-01\nuv run python ingest_ecommerce.py --date 2024-01-01      # la segunda debe omitir todo\naws s3 ls s3://$DELAB_BUCKET/raw/ --recursive --human-readable"},
                {"t": "check", "md": "La **segunda corrida** imprime `omitido` para los **3** archivos, y en S3 las fechas de modificación **no cambian**. Existen `raw/orders/dt=2024-01-01/`, `raw/customers/dt=2024-01-01/` y `raw/products/`."},
                {"t": "tarea", "md": "**Caos controlado.** (1) Cierra la segunda terminal (apaga la «API») y corre la ingesta: ¿cuántos intentos hace y qué mensaje final da? (2) Enciéndela de nuevo. (3) Corre con `AWS_PROFILE=no-existe`. Anota en `docs/caos.md` qué viste y si el error **se entiende**.", "lang": "bash", "donde": "local", "titulo": "Para la prueba 3", "code": "AWS_PROFILE=no-existe uv run python ingest_ecommerce.py --date 2024-01-01"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Ingiere los 4 lotes", "code": "for d in 2024-01-01 2024-01-08 2024-01-15 2024-01-22; do\n  uv run python ingest_ecommerce.py --date $d\ndone"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Guarda tu avance (PR)", "code": abrir_pr("feat/ingesta", "feat: ingesta idempotente de pedidos, clientes y catálogo hacia raw", "feat: ingesta idempotente hacia raw")},
                {"t": "txt", "md": "Pide la revisión de tu evaluador en el PR. Mientras llega, **autorrevisa**: abre *Files changed* y recorre la lista del PR como si el código fuera de otra persona. Cuando esté revisado, mézclalo:"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Cuando la revisión esté lista", "code": MEZCLAR_PR},
                {"t": "ask", "md": "¿Por qué guardas la clave **sin la hora de ejecución**? ¿Qué pasaría con `raw/` si la API devolviera los clientes en **otro orden** cada vez?"},
            ]},
            {"id": "calidad", "fase": "2 · Ingesta y calidad", "titulo": "Puerta de calidad, cuarentena y reconciliación", "tiempo": "90 min", "bloques": [
                {"t": "txt", "md": "Aquí aplicas lo de la Misión 04: el contrato se vuelve **código**. La puerta lee `raw/`, separa filas buenas (`curated/`) de malas (`quarantine/`) y **se niega a seguir** si la estructura cambió o hay demasiado desorden. Es [[Quarantine|cuarentena]] frente a fallar rápido, con un **umbral**."},
                {"t": "tabla", "cols": ["Situación", "Qué hace la puerta"], "filas": [
                    ["Faltan columnas, o el archivo llega vacío", "**Rechaza el lote**: código de salida 3, no escribe curated"],
                    ["Una fila incumple una regla", "La aparta a `quarantine/` con su **motivo** y sigue"],
                    ["Las filas apartadas pasan del umbral (5 %)", "**Rechaza el lote**: algo se rompió en la fuente"],
                ]},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Al empezar: tu rama", "code": rama("feat/calidad")},
                {"t": "tarea", "md": "Guarda el esqueleto como `quality.py` y **completa los 4 TODO**. Fíjate en cómo el dinero se guarda en **centavos enteros** y el correo se transforma en una huella (no sale en claro).", "lang": "python", "donde": "archivo", "titulo": "quality.py (esqueleto)", "code": QUALITY_SKEL},
                {"t": "hint", "niveles": list(H_REPETIDO)},
                {"t": "hint", "niveles": list(H_MOTIVO)},
                {"t": "hint", "niveles": list(H_REGLAS)},
                {"t": "hint", "niveles": list(H_UMBRAL)},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Un lote normal", "code": "cd ~/de-lab/misiones/p05\nset -a; source .env; set +a\nuv run python quality.py --date 2024-01-01\necho \"código de salida: $?\"                       # 0 = aceptado"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Mira la cuarentena (cuántas filas por motivo)", "code": "aws s3 cp s3://$DELAB_BUCKET/quarantine/orders/dt=2024-01-01/rejected.jsonl - | jq -r '._motivo' | sort | uniq -c"},
                {"t": "check", "md": "El informe dice `aceptado` y `columnas_nuevas` vacío. Las **correcciones** (`corregidas`) y los **motivos** de cuarentena de este lote sumarán, con los otros lotes, lo que dice tu manifiesto (la tabla de abajo te dice cómo se corresponden)."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Todos los lotes, incluido el roto", "code": "for d in 2024-01-01 2024-01-08 2024-01-15 2024-01-22; do\n  uv run python quality.py --date $d > /dev/null; echo \"$d -> código $?\"\ndone\naws s3 ls s3://$DELAB_BUCKET/curated/orders/ --recursive | grep 2024-01-22     # no debe aparecer nada"},
                {"t": "check", "md": "Los 3 lotes normales terminan en **código 0**; el lote roto (2024-01-22), en **código 3**, con `columnas_faltantes: ['amount']` y `columnas_nuevas: ['channel', 'total_amount']` en `reports/dt=2024-01-22/quality.json` y **sin** archivos en `curated/` para ese lote."},
                {"t": "txt", "md": "El esquema cambió de verdad (`total_amount` en lugar de `amount`, más una columna `channel`). Rechazar fue lo correcto: **nadie había aceptado** ese cambio. Imagina que ya hablaste con el proveedor y acordaron el **contrato v2**: ahora sí lo aceptas."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Reprocesa el lote roto con el contrato v2 (acepta total_amount como amount)", "code": "uv run python quality.py --date 2024-01-22 --contrato-v2 > /dev/null; echo \"código $?\""},
                {"t": "tabla", "cols": ["Defecto del manifiesto (`quarantine_by_reason`)", "Motivo en tu `quality.json`"], "filas": [["null_customer_id", "cliente_nulo"], ["null_product_id", "producto_nulo"], ["orphan_customer", "cliente_huerfano"], ["orphan_product", "producto_huerfano"], ["date_impossible", "fecha_invalida"], ["date_out_of_range", "fecha_fuera_de_rango"], ["amount_text + amount_negative", "importe_invalido"], ["amount_mismatch", "importe_no_cuadra"], ["dup_exact + dup_near", "pedido_duplicado"], ["`fixed.date_format_mixed`, `fixed.status_dirty`", "`corregidas` (no se apartan: se arreglan)"]]},
                {"t": "tarea", "md": "Crea `docs/reconciliacion.md`. (1) Corre el lote 4 con `--contrato-v2` (más abajo) para poder **sumar los 4 lotes**. (2) Suma `filas_entrada`, `filas_validas` y los motivos de los 4 `quality.json`. (3) Compáralos con `expected.orders` de tu manifiesto usando la tabla de correspondencias. (4) Compara `importe_total_centavos` ÷ 100 con `curated_amount_sum`. Si algo no coincide, explica qué lo causa."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Guarda tu avance (PR)", "code": abrir_pr("feat/calidad", "feat: añade la puerta de calidad con cuarentena y umbral", "feat: puerta de calidad con cuarentena")},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Cuando la revisión esté lista", "code": MEZCLAR_PR},
                {"t": "ask", "md": "¿Por qué un **umbral del 5 %** y no 0 % ni 50 %? ¿Por qué la cuarentena de un cliente sin correo **no** debe borrar sus pedidos del reporte? ¿Qué pasaría si el lote roto hubiera **publicado** el reporte?"},
            ]},
            # ===================================================================== 3 · elige UNA
            {"id": "transforma-a", "fase": "3 · Transformación (haz SOLO la que elegiste)", "titulo": "Opción A · Athena con tablas Iceberg", "tiempo": "60 min", "bloques": [
                {"t": "warn", "md": "**Haz este paso solo si tu ADR eligió A.** Si elegiste B o C, salta al paso correspondiente."},
                {"t": "txt", "md": "Athena lee el Parquet de `curated/` y construye tablas **Iceberg** (hechos, clientes y mart). Iceberg permite `DELETE`, `INSERT` y `MERGE`: justo lo que necesitas para que reprocesar un día **no duplique** nada ([[ELT]]: el dato ya está en S3 y el motor lo transforma)."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Al empezar: tu rama", "code": rama("feat/transforma-athena")},
                {"t": "consola", "donde": "aws", "titulo": "Amplía tu rol y crea el workgroup", "pasos": [
                    "**IAM → Policies → `delab-p05-pipeline-policy` → Edit → JSON**: reemplázala por la versión de abajo (cambia `TU-BUCKET` y `TU_CUENTA`) y guarda.",
                    "**Athena → Workgroups → Create workgroup**: nombre `delab-p05`, motor *Athena SQL*, resultados en `s3://TU-BUCKET/athena-results/`, **Override client-side settings** desmarcado.",
                    "Abre el workgroup → **Execution controls → Edit**: límite de **1 GB** por consulta.",
                ]},
                {"t": "code", "lang": "json", "donde": "aws", "titulo": "Política ampliada: ahora incluye Athena y Glue de SOLO esta misión", "code": POLICY_ATHENA},
                {"t": "code", "lang": "sql", "donde": "athena", "titulo": "01_setup.sql · UNA vez, una sentencia a la vez (cambia TU-BUCKET; elige el workgroup delab-p05)", "code": ATHENA_SETUP},
                {"t": "check", "md": "Con `SELECT dt, count(*) FROM delab_p05.cur_orders GROUP BY 1 ORDER BY 1` ves **3 lotes** (`dt` = el lunes de cada semana) y los conteos son iguales a las `filas_validas` de tu `quality.json`."},
                {"t": "txt", "md": "Guarda este **ejecutor** tal cual como `transform_athena.py`: corre cada sentencia de un archivo SQL, espera el resultado y exporta el mart del día."},
                {"t": "code", "lang": "python", "donde": "archivo", "titulo": "transform_athena.py (cópialo tal cual)", "code": ATHENA_RUN},
                {"t": "tarea", "md": "Guarda el SQL diario como `sql/athena/02_daily.sql` y completa los **tres `___`**. Cada sentencia termina en `;` y `{DT}` lo reemplaza el ejecutor por el día.", "lang": "sql", "donde": "athena", "titulo": "sql/athena/02_daily.sql (esqueleto)", "code": ATHENA_DAILY_SKEL},
                {"t": "hint", "niveles": list(H_ATHENA_SQL)},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Corre un lote, dos veces, y compara", "code": "cd ~/de-lab/misiones/p05\nset -a; source .env; set +a\nuv run python transform_athena.py --date 2024-01-01\ncksum data/out/2024-01-01/mart_daily_sales.csv\nuv run python transform_athena.py --date 2024-01-01\ncksum data/out/2024-01-01/mart_daily_sales.csv      # el número debe ser IGUAL"},
                {"t": "check", "md": "Las dos corridas dejan **el mismo `cksum`** y el CSV tiene una fila por categoría y país. Si cambia, algo se duplicó."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Avisa al DAG qué motor usar y corre los 3 lotes buenos", "code": "sed -i.bak 's#^DELAB_TRANSFORM=.*#DELAB_TRANSFORM=transform_athena.py#' .env && rm .env.bak\nset -a; source .env; set +a\nfor d in 2024-01-01 2024-01-08 2024-01-15; do\n  uv run python transform_athena.py --date $d\ndone"},
                {"t": "warn", "md": "**AccessDenied** no es mala noticia: es tu mínimo privilegio funcionando. Lee **qué acción** y **qué recurso** menciona el mensaje y añade **solo eso** a la política (por ejemplo, borrar archivos de `iceberg/`). Anota en `docs/iam.md` qué ampliaste y por qué."},
                {"t": "cost", "md": "Athena cobra por datos escaneados (≈ 5 USD por TB, mínimo de 10 MB por consulta; confirma el precio vigente en la página de Athena). Con estos tamaños, cada sentencia cuesta una fracción de centavo."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Guarda tu avance (PR)", "code": abrir_pr("feat/transforma-athena", "feat: transforma con Athena e Iceberg y exporta el mart del día", "feat: transformación en Athena (Iceberg)")},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Cuando la revisión esté lista", "code": MEZCLAR_PR},
                {"t": "ask", "md": "¿Qué ganas con `DELETE` + `INSERT` frente a un CTAS? ¿Qué pasaría si falla **entre** el `DELETE` y el `INSERT`?"},
            ]},
            {"id": "transforma-b", "fase": "3 · Transformación (haz SOLO la que elegiste)", "titulo": "Opción B · Snowflake (ELT en SQL)", "tiempo": "75 min", "bloques": [
                {"t": "warn", "md": "**Haz este paso solo si tu ADR eligió B.** Necesitas tu cuenta de la Misión 02 con su [[Storage integration|storage integration]] y recuerda que la prueba gratuita dura 30 días desde que te registraste."},
                {"t": "txt", "md": "Snowflake lee el Parquet de `curated/` desde un *stage* externo y construye hechos, dimensiones y el mart con SQL ([[ELT]]). Para que un script (y luego Airflow) conecte **sin abrir el navegador**, usarás **autenticación por llave**: tu computador firma, Snowflake verifica con la llave pública."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Al empezar: tu rama y la librería", "code": rama("feat/transforma-snowflake") + "\ncd misiones/p05 && uv add snowflake-connector-python"},
                {"t": "consola", "donde": "aws", "titulo": "Deja que tu rol de Snowflake LEA este bucket", "pasos": [
                    "**IAM → Roles →** el rol que creaste para tu storage integration en la Misión 02 → **Add permissions → Create inline policy → JSON**.",
                    "Permite `s3:GetObject`, `s3:GetObjectVersion`, `s3:ListBucket` y `s3:GetBucketLocation` sobre `arn:aws:s3:::TU-BUCKET` y `arn:aws:s3:::TU-BUCKET/curated/*`. Nómbrala `delab-p05-lectura`.",
                ]},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Llave para conectar sin navegador (fuera del repositorio)", "code": "mkdir -p ~/.snowflake && cd ~/.snowflake\nopenssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out delab_key.p8 -nocrypt\nopenssl rsa -in delab_key.p8 -pubout -out delab_key.pub\nchmod 600 delab_key.p8\ncat delab_key.pub      # copia lo que está ENTRE las líneas BEGIN y END"},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "Registra la llave pública en tu usuario (pega solo el texto entre las líneas BEGIN y END, en una sola línea)", "code": "ALTER USER TU_USUARIO SET RSA_PUBLIC_KEY = 'MIIBIjANBgkq...';"},
                {"t": "code", "lang": "toml", "donde": "archivo", "titulo": "~/.snowflake/connections.toml (si ya conectas con llave desde la Misión 02, solo añade esta sección)", "code": "[delab]\naccount = \"TU_ORGANIZACION-TU_CUENTA\"\nuser = \"TU_USUARIO\"\nauthenticator = \"SNOWFLAKE_JWT\"\nprivate_key_file = \"/RUTA/COMPLETA/A/.snowflake/delab_key.p8\"\nwarehouse = \"DELAB_P05_WH\"\ndatabase = \"DELAB_P05\""},
                {"t": "warn", "md": "**Nunca** pongas `delab_key.p8` dentro de `de-lab`. Si algo de esta conexión no coincide con cómo conectaste en la Misión 02, adapta **solo** la función `conectar()` del script. Tu cuenta tiene su propio *identificador*: míralo en el menú de tu cuenta en Snowflake."},
                {"t": "code", "lang": "sql", "donde": "snowflake", "titulo": "01_setup.sql · UNA vez (cambia TU-BUCKET y TU_INTEGRACION)", "code": SNOW_SETUP},
                {"t": "check", "md": "`LIST @DELAB_P05.CURATED.STG_CURATED;` muestra los archivos `.parquet` de `curated/`. Si da un error de permisos, revisa la política de lectura que añadiste a tu rol."},
                {"t": "code", "lang": "python", "donde": "archivo", "titulo": "transform_snowflake.py (cópialo tal cual)", "code": SNOW_RUN},
                {"t": "tarea", "md": "Guarda el SQL diario como `sql/snowflake/02_daily.sql` y completa los **tres `___`**.", "lang": "sql", "donde": "snowflake", "titulo": "sql/snowflake/02_daily.sql (esqueleto)", "code": SNOW_DAILY_SKEL},
                {"t": "hint", "niveles": list(H_SNOW_SQL)},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Corre un lote, dos veces, y compara", "code": "cd ~/de-lab/misiones/p05\nset -a; source .env; set +a\nuv run python transform_snowflake.py --date 2024-01-01\ncksum data/out/2024-01-01/mart_daily_sales.csv\nuv run python transform_snowflake.py --date 2024-01-01\ncksum data/out/2024-01-01/mart_daily_sales.csv      # el número debe ser IGUAL"},
                {"t": "check", "md": "Las dos corridas dejan el mismo `cksum`. En Snowflake, `SELECT COUNT(*) FROM DELAB_P05.CURATED.FACT_ORDERS WHERE order_date = '2024-01-01'` da el mismo número que las filas válidas de tu `quality.json`."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Avisa al DAG qué motor usar y corre los 3 lotes buenos", "code": "sed -i.bak 's#^DELAB_TRANSFORM=.*#DELAB_TRANSFORM=transform_snowflake.py#' .env && rm .env.bak\nset -a; source .env; set +a\nfor d in 2024-01-01 2024-01-08 2024-01-15; do\n  uv run python transform_snowflake.py --date $d\ndone"},
                {"t": "cost", "md": "Un warehouse XSMALL consume **1 crédito por hora encendido**, facturado por segundo con un mínimo de 60 s cada vez que se reanuda. Cada corrida dura uno o dos minutos: unas centésimas de crédito por día. Comprueba tu consumo real en *Admin → Cost management* y **no dejes** el warehouse sin auto-suspend."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Guarda tu avance (PR)", "code": abrir_pr("feat/transforma-snowflake", "feat: transforma con Snowflake y exporta el mart del día", "feat: transformación en Snowflake")},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Cuando la revisión esté lista", "code": MEZCLAR_PR},
                {"t": "ask", "md": "¿Qué tuviste que **dejar fuera del repositorio** para que Snowflake conecte, y por qué? ¿Qué cambia si alguien más ejecuta tu pipeline?"},
            ]},
            {"id": "transforma-c", "fase": "3 · Transformación (haz SOLO la que elegiste)", "titulo": "Opción C · Python (Polars) antes de cargar", "tiempo": "45 min", "bloques": [
                {"t": "warn", "md": "**Haz este paso solo si tu ADR eligió C.** No necesitas ningún servicio extra: toda la transformación vive en tu código."},
                {"t": "txt", "md": "Polars lee el Parquet de `curated/`, construye el mart con **joins y agregaciones** y lo deja en `mart/` (S3) y en un CSV local. La lógica de negocio queda **en tu código**: se prueba fácil y no cuesta nada, pero **tú** cargas con el escalado y no hay historia de dimensiones."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Al empezar: tu rama", "code": rama("feat/transforma-polars")},
                {"t": "tarea", "md": "Guarda el esqueleto como `transform_polars.py` y **completa los 3 TODO**.", "lang": "python", "donde": "archivo", "titulo": "transform_polars.py (esqueleto)", "code": POLARS_SKEL},
                {"t": "hint", "niveles": list(H_POLARS)},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Corre un lote, dos veces, y compara", "code": "cd ~/de-lab/misiones/p05\nset -a; source .env; set +a\nuv run python transform_polars.py --date 2024-01-01\ncksum data/out/2024-01-01/mart_daily_sales.csv\nuv run python transform_polars.py --date 2024-01-01\ncksum data/out/2024-01-01/mart_daily_sales.csv      # el número debe ser IGUAL"},
                {"t": "check", "md": "Las dos corridas dejan el mismo `cksum`, y existe `mart/daily_sales/dt=2024-01-01/daily_sales.parquet` en S3."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Corre los 3 lotes buenos", "code": "for d in 2024-01-01 2024-01-08 2024-01-15; do\n  uv run python transform_polars.py --date $d\ndone"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Guarda tu avance (PR)", "code": abrir_pr("feat/transforma-polars", "feat: transforma con Polars y deja el mart del día", "feat: transformación en Python (Polars)")},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Cuando la revisión esté lista", "code": MEZCLAR_PR},
                {"t": "ask", "md": "Tu mart sale de un `group_by`. ¿Qué pasaría con **100 veces más pedidos** en una sola máquina? ¿Qué cambiarías primero?"},
            ]},
            # ===================================================================== 4
            {"id": "reporte", "fase": "4 · Reporte y orquestación", "titulo": "Reporte diario y reconciliación independiente", "tiempo": "40 min", "bloques": [
                {"t": "txt", "md": "El reporte final **no confía** en el motor: recalcula el ingreso directamente desde `curated/` y lo compara con el mart. Dos caminos distintos que dan el mismo número son una prueba; uno solo es una opinión. Si algo no cuadra, **no publica**. Esto es [[Reconciliation|reconciliar]]."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Al empezar: tu rama", "code": rama("feat/reporte")},
                {"t": "code", "lang": "python", "donde": "archivo", "titulo": "report.py (cópialo tal cual; léelo entero antes de correrlo)", "code": REPORT},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Genera el reporte de un lote", "code": "cd ~/de-lab/misiones/p05\nset -a; source .env; set +a\nuv run python report.py --date 2024-01-01\necho \"código de salida: $?\"                   # 0 = todas las cuentas cuadran\naws s3 ls s3://$DELAB_BUCKET/reports/dt=2024-01-01/"},
                {"t": "check", "md": "El reporte muestra ingreso y pedidos del día, la calidad del lote y **seis cuentas con ✔**. En S3 aparecen `reporte.md` y `quality.json` del día."},
                {"t": "tarea", "md": "**Rómpelo a propósito.** Abre `data/out/2024-01-01/mart_daily_sales.csv` en VS Code, cambia un valor de `revenue_cents`, guarda y corre `report.py` otra vez. ¿Qué cuenta falla y cuál es el código de salida? Luego **vuelve a generar** el CSV con tu motor para dejarlo bien."},
                {"t": "tarea", "md": "El manifiesto no trae ingresos por categoría, pero sí `expected.orders.curated_amount_sum` (la suma de importes de los pedidos buenos, de **todos** los estados, de los 4 lotes). Suma el `importe_total_centavos` de tus 4 `quality.json` y compáralo en `docs/reconciliacion.md`: si coincide, tu curated es exactamente lo que la Data Factory dice que debería ser."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Guarda tu avance (PR)", "code": abrir_pr("feat/reporte", "feat: añade el reporte diario con reconciliación independiente", "feat: reporte diario con reconciliación")},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Cuando la revisión esté lista", "code": MEZCLAR_PR},
                {"t": "ask", "md": "¿Por qué el reporte **no lleva la hora** dentro del archivo? ¿Dónde queda entonces la hora de publicación y para qué sirve?"},
            ]},
            {"id": "dag", "fase": "4 · Reporte y orquestación", "titulo": "Orquesta con Airflow 3 y demuestra la idempotencia", "tiempo": "110 min", "bloques": [
                {"t": "txt", "md": "Ahora una sola pieza ejecuta todo en orden, reintenta lo que merece reintento y **avisa** cuando algo falla. Reutilizas el Airflow de la Misión 03: no se instala nada. Cada tarea corre un script de tu carpeta con `uv run`, así Airflow **no necesita** tus librerías."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Al empezar: tu rama", "code": rama("feat/dag")},
                {"t": "tarea", "md": "Guarda el esqueleto como `dags/ecommerce_semanal.py` y **completa los 3 TODO**. Fíjate en las decisiones ya tomadas: la calidad y el reporte llevan `retries=0` (un lote malo no mejora reintentando) y el resto reintenta dos veces.", "lang": "python", "donde": "archivo", "titulo": "dags/ecommerce_semanal.py (esqueleto)", "code": DAG_SKEL},
                {"t": "hint", "niveles": list(H_AVISAR)},
                {"t": "hint", "niveles": list(H_DAG)},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Arranca Airflow con tus variables y la carpeta de DAGs de esta misión", "code": "cd ~/de-lab/misiones/p05\nset -a; source .env; set +a\nexport AIRFLOW__CORE__DAGS_FOLDER=\"$PWD/dags\"     # Airflow solo mirará esta carpeta\n# Arranca Airflow EXACTAMENTE como lo hiciste en la Misión 03 (está en tu docs/inventario.md),\n# con el mismo AIRFLOW_HOME. Por ejemplo:  airflow standalone"},
                {"t": "warn", "md": "Airflow debe arrancar **desde esta terminal**, con las variables ya cargadas: de ahí hereda `DELAB_BUCKET` y `AWS_PROFILE`. Si ya estaba corriendo, páralo con `Ctrl+C` y arráncalo de nuevo. En Windows, todo esto va en **WSL2**."},
                {"t": "consola", "donde": "url", "titulo": "En la interfaz de Airflow (normalmente http://localhost:8080)", "pasos": [
                    "Busca `ecommerce_semanal`. Si no aparece, mira **Dag Processor / import errors**: casi siempre es un error de sintaxis en tu archivo.",
                    "Actívalo (quita la pausa) y lanza **una** ejecución manual para la fecha lógica `2024-01-08`.",
                    "Abre la tarea `ingestar` → **Rendered Template** y confirma que el argumento `fecha` es `2024-01-08`: ese es el día que se procesa.",
                    "Cuando las cuatro tareas estén en verde, abre el **log** de cada una y encuentra las líneas `omitido` / `sentencia lista` / `✔`.",
                ]},
                {"t": "tarea", "md": "**Demuestra idempotencia con un backfill.** Haz un *backfill* del `2024-01-01` al `2024-01-15` (la interfaz tiene el botón, o usa el comando que aprendiste en la Misión 03). Luego **repite** el backfill de un día ya hecho. Comprueba que en S3 las fechas de modificación de `raw/` **no cambian** y que el `cksum` del CSV del mart es **igual**."},
                {"t": "tarea", "md": "**Rompe algo a propósito (2 pruebas).** (1) Haz *backfill* del lote roto `2024-01-22`: ¿qué tarea falla, cuáles quedan en `upstream_failed`, qué línea aparece en `alertas.log` y por qué no reintentó la calidad? (2) Apaga la «API» de clientes y relanza un día: ¿cuántos intentos ves en el log de `ingestar`? Vuelve a encenderla y usa **Clear** para reintentar solo esa tarea. Anota todo en `docs/caos.md`."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Lee tus alertas", "code": "cat ~/de-lab/misiones/p05/alertas.log"},
                {"t": "check", "md": "Tienes **3 ejecuciones verdes**, **1 roja** (el lote roto, fallando en `calidad` con `reportar` y `transformar` en `upstream_failed`) y al menos **una línea** en `alertas.log` por cada falla definitiva."},
                {"t": "warn", "md": "En Airflow 3 las ejecuciones manuales y las programadas **no siempre usan la misma fecha lógica**. Por eso verificas `{{ ds }}` en *Rendered Template* en lugar de suponerlo. Tampoco existe ya el SLA por tarea de versiones anteriores: tu SLA lo medirás con la hora del reporte en S3."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Guarda tu avance (PR)", "code": abrir_pr("feat/dag", "feat: orquesta el pipeline semanal con Airflow", "feat: DAG diario con reintentos y alertas")},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Cuando la revisión esté lista", "code": MEZCLAR_PR},
                {"t": "ask", "md": "¿Qué tarea **no** debería reintentarse y por qué? ¿Qué pasaría si `ingestar` reintentara 50 veces con un token vencido?"},
            ]},
            {"id": "runbook", "fase": "4 · Reporte y orquestación", "titulo": "Runbook y simulacro de incidente", "tiempo": "40 min", "bloques": [
                {"t": "txt", "md": "Un [[Runbook|runbook]] es el instructivo para la persona que atiende un fallo **a las 3 a.m.** sin conocer tu código (como el instructivo del extintor: se escribe antes del incendio). Cada incidente lleva cuatro cosas: **síntoma, cómo confirmarlo, cómo arreglarlo y cómo reprocesar**."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Al empezar: tu rama", "code": rama("docs/runbook")},
                {"t": "tarea", "md": "Crea `docs/RUNBOOK.md` con la plantilla y completa **los cinco incidentes** con lo que viste en tus pruebas de caos. Los comandos deben ser **exactos**, copiables.", "lang": "markdown", "donde": "archivo", "titulo": "docs/RUNBOOK.md (plantilla)", "code": RUNBOOK_MD},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Para la sección «Cómo mido el SLA»", "code": "aws s3api head-object --bucket $DELAB_BUCKET --key reports/dt=2024-01-08/reporte.md --query LastModified --output text"},
                {"t": "tarea", "md": "**Simulacro con tu propio runbook.** (1) Cierra tu sesión de AWS con `aws sso logout`, relanza un día en Airflow y mira cómo falla. (2) **Sin mirar tu código**, resuelve el incidente siguiendo **solo** tu runbook (vuelve a iniciar sesión con `aws sso login --profile admin` y reintenta la tarea). Anota qué faltaba y corrige el runbook.", "lang": "bash", "donde": "local", "titulo": "Provoca el incidente", "code": "aws sso logout"},
                {"t": "check", "md": "Tu runbook resolvió el incidente **sin que consultaras otra cosa**, y quedaron anotadas las correcciones que le hiciste (en el commit)."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Guarda tu avance (PR)", "code": abrir_pr("docs/runbook", "docs: añade el runbook y el simulacro de incidente", "docs: runbook del pipeline semanal")},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Cuando la revisión esté lista", "code": MEZCLAR_PR},
                {"t": "ask", "md": "¿Qué incidente **no** pusiste en el runbook y es el más probable en un mes? ¿Qué alerta te avisaría **antes** de que lo vea Marta?"},
            ]},
            # ===================================================================== 5
            {"id": "cierre-pr", "fase": "5 · Cierra", "titulo": "ADR final, README y Pull Request de entrega", "tiempo": "50 min", "bloques": [
                {"t": "txt", "md": "Cierra como se cierra en un equipo: con tus **números** en el ADR, un README que permita a otra persona correrlo todo y un Pull Request final. Compara el motor que elegiste con los otros dos: el tuyo, con medidas; los otros, con razonamiento marcado como **estimado**."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Al empezar: tu rama", "code": rama("docs/cierre")},
                {"t": "tarea", "md": "Completa el **ADR-001 final** con tus mediciones: duración de una corrida (mira el **Gantt** de Airflow), costo, piezas que operas, pasos para reprocesar un día y qué pasa si llega una columna nueva. Deja claro **cuándo cambiarías de opción**. Completa también la **ficha de trade-offs** de más abajo (en *Punto de decisión*)."},
                {"t": "tarea", "md": "Escribe `misiones/p05/README.md`: qué hace el pipeline, el **diagrama final**, cómo prepararlo, cómo correr un día y cómo reprocesar, dónde están el runbook y el ADR, y el **resultado de un reporte** de ejemplo."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "PR final", "code": abrir_pr("docs/cierre", "docs: añade el ADR final y el README de la misión 05", "docs: ADR final y README de la misión 05")},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Cuando la revisión esté lista, mézclalo y marca la entrega", "code": MEZCLAR_PR + "\ngit tag -a p05-v1 -m \"Misión 05: entrega\"\ngit push origin p05-v1"},
                {"t": "check", "md": "`gh pr list --state merged` muestra **al menos 7 PRs** mezclados (diseño, plantilla, cimientos, ingesta, calidad, transformación, reporte, DAG, runbook y cierre), todos con commits convencionales."},
                {"t": "ask", "md": "Mirando tu historial de PRs, ¿cuál fue el cambio **más arriesgado**? ¿Quién lo revisó y qué le preguntó?"},
            ]},
        ],
        "decision": {
            "titulo": "¿Dónde transformas?",
            "contexto": "Las tres opciones **funcionan** para los tamaños de esta misión. La pregunta es cuál elegirías **para quién, con qué volumen y con qué costo de operarla**. Construyes **una**; de las otras dos argumentas con razonamiento, marcado como *estimado*.",
            "opciones": [
                {"id": "A", "nombre": "Athena sobre S3 (tablas Iceberg)", "desc": "El dato se queda en el lago; Athena lo transforma con SQL y Iceberg permite reemplazar un día de forma transaccional.", "pros": "Sin servidores que encender; se paga por consulta; el mismo S3 que ya usas; reprocesar un día es `DELETE` + `INSERT`.", "contras": "Más permisos que cuidar (Athena, Glue, S3); cada consulta tiene latencia de arranque; dependes de buenas particiones y del tamaño de archivos."},
                {"id": "B", "nombre": "Snowflake (ELT en SQL)", "desc": "Cargas lo validado a un warehouse y transformas con SQL; ideal cuando muchas personas consultan.", "pros": "SQL potente, `MERGE`, recursos independientes por equipo, buen rendimiento para consultas de negocio.", "contras": "Cobra por tiempo de cómputo encendido; más credenciales y una cuenta extra que operar; el dato vive en otro sistema."},
                {"id": "C", "nombre": "Python (Polars o pandas) antes de cargar", "desc": "Transformas en tu propio código y dejas el resultado listo en S3.", "pros": "Sin servicios extra ni costo adicional; lógica fácil de probar; arranque rapidísimo.", "contras": "Escalas con tu máquina; sin historia de dimensiones; las reglas quedan en código y las lee menos gente que SQL."},
            ],
            "instruccion": "Rellena con **números tuyos** el motor que construiste y con razonamiento explícito (escribe «estimado») para los otros dos. Si una celda no aplica, escribe `n/a` y explica por qué en tu ADR.",
            "filas": [
                "Duración de una corrida semanal de la transformación (Gantt de Airflow)",
                "Costo de una corrida (USD o créditos)",
                "Piezas que debes operar (servicios, permisos, secretos)",
                "Pasos para **reprocesar un día**",
                "Qué pasa si llega una **columna nueva**",
                "Dónde viven las reglas de negocio y quién puede leerlas",
                "Cuánto cuesta **depurar** un error (¿dónde miras?)",
                "Qué pasa con **100 veces más** pedidos",
                "Tu veredicto en una frase",
            ],
        },
        "cierre": {
            "entrega": [
                "**Diseño aprobado antes de construir:** `docs/diseno.md`, contratos, política de calidad, SLA y ADR borrador, con luz verde de tu evaluador en un PR.",
                "**Ingesta idempotente** de tres fuentes (CSV, API paginada y Parquet) hacia `raw/`, con reintentos; correrla dos veces no cambia nada.",
                "**Puerta de calidad** con contrato en código, cuarentena con motivos, umbral y rechazo del lote roto.",
                "**Reconciliación** con tu manifiesto y con un recálculo independiente en el reporte.",
                "**Transformación en el motor que elegiste**, idempotente por día, con el mismo mart cada vez que se repite.",
                "**DAG de Airflow** con reintentos selectivos, alertas que funcionan y *backfill* demostrado.",
                "**Runbook** probado en un simulacro.",
                "**ADR-001 final** con tus números y **ficha de trade-offs** completa.",
                "**Historial de Git en equipo:** una rama y un PR por pieza, commits convencionales, y tus dos conflictos resueltos.",
                "**Teardown verificado** (todo lo de abajo).",
            ],
            "teardown": [
                {"t": "Guarda tus evidencias **en el repositorio**: un reporte de ejemplo, `quality.json`, `alertas.log` (cópialo a `docs/`), capturas del grid y del Gantt de Airflow y tu ADR. Después de borrar no podrás recuperarlas."},
                {"t": "Detén lo que dejaste corriendo: Airflow (`Ctrl+C` en su terminal) y la «API» de clientes (`Ctrl+C` en la segunda terminal). Antes de apagar Airflow, **pausa** el DAG `ecommerce_semanal` en su interfaz.", "lang": "bash", "donde": "local", "titulo": "Olvida las variables de esta misión", "code": "unset AIRFLOW__CORE__DAGS_FOLDER DELAB_TRANSFORM DELAB_BUCKET DELAB_UMBRAL DELAB_API DELAB_OUT_DIR DELAB_ECOM_DIR"},
                {"t": "**Si hiciste la opción B (Snowflake):** borra lo que creaste y limpia la llave.", "lang": "sql", "donde": "snowflake", "titulo": "Snowflake", "code": "DROP DATABASE IF EXISTS DELAB_P05;\nDROP WAREHOUSE IF EXISTS DELAB_P05_WH;\nALTER USER TU_USUARIO UNSET RSA_PUBLIC_KEY;"},
                {"t": "**Opción B · en tu computador:** borra la llave y quita la sección `[delab]` de `~/.snowflake/connections.toml`. En **IAM**, elimina la política en línea `delab-p05-lectura` del rol de tu integración.", "lang": "bash", "donde": "local", "titulo": "Quita la llave privada", "code": "rm -f ~/.snowflake/delab_key.p8 ~/.snowflake/delab_key.pub"},
                {"t": "**Si hiciste la opción A (Athena):** elimina las tablas, la vista y la base de datos (las externas no borran datos de S3; eso lo hace el paso de S3).", "lang": "sql", "donde": "athena", "titulo": "Athena", "code": "DROP VIEW IF EXISTS delab_p05.dim_product;\nDROP TABLE IF EXISTS delab_p05.mart_daily_sales;\nDROP TABLE IF EXISTS delab_p05.dim_customer;\nDROP TABLE IF EXISTS delab_p05.fact_orders;\nDROP TABLE IF EXISTS delab_p05.cur_products;\nDROP TABLE IF EXISTS delab_p05.cur_customers;\nDROP TABLE IF EXISTS delab_p05.cur_orders;\nDROP DATABASE IF EXISTS delab_p05;"},
                {"t": "S3: vacía y elimina el bucket completo (usa tu perfil `admin`).", "lang": "bash", "donde": "local", "titulo": "S3", "code": "cd ~/de-lab/misiones/p05\nset -a; source .env; set +a     # recarga DELAB_BUCKET (por si abriste una terminal nueva)\naws s3 rm s3://$DELAB_BUCKET --recursive --dryrun --profile admin    # mira qué borraría\naws s3 rb s3://$DELAB_BUCKET --force --profile admin"},
                {"t": "**Si hiciste la opción A · consola de AWS** → Athena → Workgroups: selecciona `delab-p05` y **Delete**. Luego Glue → Databases: comprueba que `delab_p05` **ya no existe**."},
                {"t": "**Consola de AWS** → IAM (higiene, no cuesta): elimina el rol `delab-p05-pipeline-role` y la política `delab-p05-pipeline-policy`. Después quita el bloque `[profile delab-p05]` de `~/.aws/config`."},
                {"t": "Local: borra los datos descargados y generados (no se suben a GitHub).", "lang": "bash", "donde": "local", "titulo": "Local", "code": "rm -rf ~/de-lab/misiones/p05/data"},
                {"t": "**Mañana**, revisa *Billing → Bills* o *Cost Explorer*: no debe aparecer ningún cargo nuevo de S3 ni de Athena. Si hiciste B, confirma en Snowflake que el warehouse **no** está encendido. Anota el costo total de la misión en tu README."},
            ],
            "retro": [
                "¿Qué decisión de tu diseño aprobado cambiaste al construir, y por qué?",
                "¿Qué te sorprendió en los números (filas en cuarentena, tiempos, costo)?",
                "¿Qué incidente no habías previsto y ya está en tu runbook?",
                "¿Qué concepto de Git sientes que aún no podrías explicar sin mirar tus notas?",
            ],
            "pitch": {
                "guia": "En 30 segundos explica a Marta **cómo sabes que el número del reporte es correcto** y qué pasa si mañana llega un archivo roto.",
                "ejemplo": "Cada día, antes de calcular nada, una puerta de calidad aplica el contrato: lo que falla va a cuarentena con su motivo, y si es demasiado, el lote se rechaza y me avisan. Después, el reporte recalcula el ingreso por un camino independiente y no se publica si no coincide con el mart...",
            },
            "practica": [
                {"en": "How would you design a daily batch pipeline before building it, and what would you review with a stakeholder first?", "es": "¿Cómo diseñarías un pipeline batch periódico antes de construirlo y qué revisarías primero con quien lo pide?"},
                {"en": "What do you do with bad rows: fail the whole batch, quarantine them, or flag them?", "es": "¿Qué haces con las filas malas: fallar todo el lote, apartarlas o marcarlas?"},
                {"en": "How do you prove that the numbers in a report are correct?", "es": "¿Cómo demuestras que los números de un reporte son correctos?"},
                {"en": "Explain the difference between merge and rebase and when you would use each.", "es": "Explica la diferencia entre merge y rebase y cuándo usarías cada uno."},
                {"en": "What goes into a runbook, and how do you know it works?", "es": "¿Qué lleva un runbook y cómo sabes que funciona?"},
            ],
            "reunion": """En el **oral de cierre (30 min)** vas a:

1. **Mostrar** (5 min): tu repositorio (historial de PRs), el reporte de un día y el DAG corriendo, y el bucket vacío después del teardown.
2. **Responder** (≈ 15 min): preguntas abiertas sobre tu diseño, tu calidad, tu motor, tu orquestación y tu Git.
3. **Transferir** (≈ 10 min): tu evaluador cambiará una condición (un esquema nuevo, 100 veces más datos, un SLA más estricto) y te pedirá que rediseñes en voz alta.

**Trae abiertos:** tu diseño aprobado, tu ADR final y tu runbook. **Tu diseño ya lo viste con tu evaluador antes de construir:** hoy se trata de lo que aprendiste al hacerlo.""",
        },
    },

    # =========================================================================================
    "evaluador": {
        "resumen": """Misión jefe de la Temporada 1: integra ingesta idempotente, calidad, un motor de transformación a elección, Airflow, runbook y Git en equipo. **Prioriza**: (1) diseño aprobado **antes** de construir, (2) calidad y reconciliación demostrables, (3) idempotencia de punta a punta, (4) operación (alertas y runbook probado), (5) historial de Git que se lea.

**Hay dos momentos tuyos.** El **checkpoint de diseño** (20–25 min, antes de que construya): revisa su PR de diseño y da luz verde **por escrito** en el PR. Y la **reunión de cierre** (30 min). Antes de esta última revisa el repositorio, los PRs y el teardown (≈ 30 min).

**No hay cifras fijas:** los datos salen de la Data Factory del estudiante con su propia semilla. La clave son **identidades** que deben cumplirse (por ejemplo, filas de entrada = válidas + cuarentena, y el conteo por motivo = su manifiesto). Las tres opciones de motor son válidas si están justificadas; lo que no es válido es elegir sin razones o no poder explicar qué construyó.""",
        "conceptos_nucleo": [
            {"k": "Medallion architecture", "nombre": "Capas raw, curated y mart", "insignia": "🏅 Capas claras"},
            {"k": "Data contract", "nombre": "Contratos de datos como código", "insignia": "📜 Contrato vivo"},
            {"k": "Reconciliation", "nombre": "Reconciliación independiente", "insignia": "⚖️ Cuentas que cuadran"},
            {"k": "Runbook", "nombre": "Runbook probado en un simulacro", "insignia": "📟 Listo para las 3 a.m."},
            {"k": "Merge vs rebase", "nombre": "Git en equipo (PRs, conflictos, merge vs rebase)", "insignia": "🌿 Git de equipo"},
        ],
        "checklist": [
            {"id": "c1", "item": "**Diseño antes de construir**, con luz verde previa", "verificar": "`docs/diseno.md` con las 9 secciones. En GitHub, el PR de diseño (`docs/diseno`) tiene comentario o aprobación tuyos **anteriores** al primer commit de código (compara fechas). El diagrama coincide con lo construido o el cambio está explicado.", "rojas": "Diseño escrito después del código; PR sin revisión; diagrama que no corresponde; ADR ya «decidido» sin razones.", "pts": 7},
            {"id": "c2", "item": "**Contratos de datos** y política de filas malas", "verificar": "`docs/contratos.md` por fuente: columnas, tipos y reglas. Una tabla clara de qué pasa con cada tipo de problema (estructura, fila, umbral) y por qué.", "rojas": "Contrato vago («datos limpios»); la misma respuesta para todo; reglas sin justificar; correo en claro sin pensarlo.", "pts": 4},
            {"id": "c3", "item": "**Ingesta idempotente** y segura", "verificar": "Pídele correr `ingest_ecommerce.py` dos veces en vivo: la segunda dice `omitido` ×3 y las fechas de S3 no cambian. Revisa: huella por contenido, 403 ≠ 404, paginación con freno, reintentos con backoff, rol de mínimo privilegio (sin `s3:*`) y `.env` fuera del repo.", "rojas": "Clave con fecha de ejecución; `except: pass`; sin freno de páginas; llaves o contraseñas en el repo; rol con `Resource: *`.", "pts": 6},
            {"id": "c4", "item": "**Puerta de calidad**, cuarentena y reconciliación con su manifiesto", "verificar": "`quality.json` de un día: `filas_entrada = filas_validas + filas_cuarentena`, y los conteos por motivo **coinciden con su manifiesto**. El día roto termina en código 3 y no deja nada en `curated/`. `docs/reconciliacion.md` explica diferencias.", "rojas": "No reconcilia con el manifiesto; el lote roto se publica; umbral sin justificar; filas eliminadas sin rastro.", "pts": 7},
            {"id": "c5", "item": "**Transformación** en el motor elegido, idempotente y coherente con el ADR", "verificar": "Dos corridas del mismo lote dejan el mismo `cksum` del CSV del mart. El mart cumple la regla del ingreso (solo `paid` y `shipped`) y usa centavos. Lo construido es lo que dice su ADR.", "rojas": "Reprocesar duplica filas; ingreso que suma reembolsados o cancelados; decimales en lugar de centavos; construyó otra opción distinta a la de su ADR.", "pts": 6},
            {"id": "c6", "item": "**DAG de Airflow**: reintentos selectivos, alertas y backfill idempotente", "verificar": "Grid con 3 verdes y el lote roto en rojo (`calidad` falla, el resto `upstream_failed`). `alertas.log` tiene una línea por falla definitiva. `retries=0` en calidad y reporte, con razón. Repetir un backfill no cambia `raw/` ni el mart.", "rojas": "Reintenta lo que no mejora; alertas que no se disparan; el DAG reimplementa la lógica en vez de llamar a los scripts; sin evidencia de backfill repetido.", "pts": 7},
            {"id": "c7", "item": "**Runbook** probado", "verificar": "`docs/RUNBOOK.md` con los cinco incidentes (síntoma, confirmación, arreglo, reproceso) y comandos exactos. Pídele resolver, solo con su runbook, el incidente de credenciales vencidas.", "rojas": "Runbook genérico; comandos que no funcionan; no lo probó; nada sobre cómo medir el SLA.", "pts": 3},
            {"id": "c8", "item": "**ADR final y ficha de trade-offs** con números propios", "verificar": "ADR-001 con las tres opciones, números **medidos** del motor elegido y estimaciones **marcadas** para los otros; dice cuándo cambiaría de opción. Compara contra las magnitudes de la clave.", "rojas": "Veredicto sin números; copia idéntica entre opciones; no menciona el costo de operar.", "pts": 3},
            {"id": "c9", "item": "**Git en equipo**", "verificar": "`gh pr list --state merged`: un PR por pieza (≥ 7), con descripción de la plantilla y commits convencionales. Pídele explicar la diferencia entre sus dos conflictos (burbuja vs línea recta) y cuándo **no** usaría rebase.", "rojas": "Commits directos a `main`; un solo PR gigante; mensajes como «cambios»; no distingue merge de rebase.", "pts": 5},
            {"id": "c10", "item": "**Teardown** verificado y costo reportado", "verificar": "S3, Athena (workgroup y base), Glue, IAM y, si hizo B, Snowflake (base y warehouse) sin recursos de la misión. Ya quitó la llave y la sección de `connections.toml`. Costo anotado en el README.", "rojas": "Bucket o workgroup aún existentes; warehouse sin suspender; llave privada en disco; nunca revisó costos.", "pts": 2},
        ],
        "preguntas": [
            {"id": "P5-01", "proyectos": [5], "tipo": "diseno",
             "es": "Cuéntame tu diseño sin mirar el código. ¿Qué cambió entre lo que aprobamos y lo que construiste, y por qué?",
             "en": "Walk me through your design without looking at the code. What changed between what we approved and what you built, and why?",
             "intencion": "Evalúa si el diseño fue **una herramienta de pensamiento** (y se ajustó con criterio) o un trámite.",
             "anclas": {1: "Recita componentes sin orden; dice que no cambió nada o que «lo hizo igual».", 2: "Describe el flujo, pero no puede justificar decisiones ni dice qué cambió.", 3: "Explica capas, contratos, calidad y SLA con razones; nombra uno o dos cambios reales y por qué los hizo.", 4: "Además relaciona cada decisión con un riesgo del diseño, reconoce un error de su diseño original y propone qué revisaría con más datos."},
             "errores": ["Describir tecnologías en lugar de decisiones", "Defender el diseño original aunque la evidencia lo contradiga"],
             "repreguntas": ["¿Qué fue lo más frágil de tu diseño y cómo lo sabes?", "¿Qué le preguntaste tú a Marta que no estaba en el ticket?"]},
            {"id": "P5-02", "proyectos": [5], "tipo": "depuracion",
             "es": "Mañana el proveedor renombra una columna de los pedidos. ¿Qué pasa en tu pipeline, quién se entera primero y qué haces?",
             "en": "Tomorrow the provider renames an order column. What happens in your pipeline, who finds out first, and what do you do?",
             "intencion": "Evalúa **schema drift**, contrato en código y política de rechazo del lote.",
             "anclas": {1: "«Fallaría» sin saber dónde; o «no pasaría nada».", 2: "Sabe que la validación fallaría, pero no el efecto en las capas siguientes ni quién se entera.", 3: "Describe: la puerta detecta columnas faltantes, rechaza el lote (código 3), no escribe curated, avisa por el DAG y el reporte del día no se publica; sabe cómo reprocesar tras corregir.", 4: "Además distingue columna nueva (se ignora y se avisa) de renombrada (se rechaza), propone versionar el contrato y negociar con el proveedor."},
             "errores": ["Pensar que el motor SQL lo detectaría solo", "Ajustar el código para «que pase» sin hablar con el proveedor"],
             "repreguntas": ["¿Y si llega una columna **extra**?", "¿Cómo se vería en tu `quality.json`?"]},
            {"id": "P5-03", "proyectos": [5], "tipo": "escenario",
             "es": "Te piden reprocesar todo el mes de marzo mientras el pipeline sigue corriendo cada día. ¿Qué puede salir mal y cómo lo evitas?",
             "en": "You're asked to reprocess all of March while the pipeline keeps running daily. What can go wrong and how do you avoid it?",
             "intencion": "Evalúa **idempotencia por día**, backfills seguros y concurrencia.",
             "anclas": {1: "«Lo vuelvo a correr» sin pensar en duplicados.", 2: "Sabe que no debe duplicar, pero no explica por qué su pipeline no lo hace ni qué pasa en paralelo.", 3: "Explica claves por día, `omitido` por huella, `DELETE`+`INSERT`/`MERGE` por día; limita ejecuciones concurrentes (`max_active_runs`) y compara el resultado antes y después.", 4: "Además propone ventanas, verificación por reconciliación antes de publicar y qué haría si un día del backfill falla a la mitad."},
             "errores": ["Confundir backfill con reintento", "Olvidar que el reporte ya publicado quedaría desactualizado"],
             "repreguntas": ["¿Qué pasa si se corta a mitad del día 15?", "¿Cómo avisas a quienes ya vieron el reporte original?"]},
            {"id": "P5-04", "proyectos": [5], "tipo": "tradeoff",
             "es": "Defiende tu política de calidad: ¿por qué cuarentena para unas filas y rechazar el lote para otras? ¿Por qué ese umbral?",
             "en": "Defend your quality policy: why quarantine some rows and reject the whole batch for others? Why that threshold?",
             "intencion": "Evalúa criterio entre **fallar rápido** y **apartar y seguir**, y su relación con la señal de que la fuente se rompió.",
             "anclas": {1: "«Así lo hice en la M04» o «5 % porque sí».", 2: "Distingue los casos, pero el umbral no tiene justificación.", 3: "Estructura = rechazar (nada confiable); fila = apartar con rastro; umbral porque un porcentaje alto indica un problema sistémico; lo calibra con su manifiesto.", 4: "Además cuantifica el costo de cada error (falso rechazo vs publicar basura), propone alertar por tendencia y revisar el umbral con datos reales."},
             "errores": ["Poner el umbral en 0 % o 50 % sin razones", "No dejar rastro de lo rechazado"],
             "repreguntas": ["¿Qué pasa si el negocio quiere ver las filas de cuarentena?", "¿Y si el 6 % son devoluciones legítimas?"]},
            {"id": "P5-05", "proyectos": [5], "tipo": "concepto",
             "es": "¿Cómo sabes que el número del reporte es correcto? No me digas «porque el SQL está bien».",
             "en": "How do you know the report's number is correct? Don't tell me \"because the SQL is right\".",
             "intencion": "Evalúa **reconciliación independiente** y escepticismo sano sobre el propio código.",
             "anclas": {1: "«Revisé el SQL / me da algo razonable».", 2: "Compara algo con la fuente, pero con el mismo código que lo produjo.", 3: "Explica el recálculo desde curated por otro camino, las seis cuentas de `report.py`, y que no publica si no cuadran; usa su manifiesto como verdad.", 4: "Además propone pruebas con datos de respuesta conocida, monitoreo de tendencias y qué errores la reconciliación **no** atrapa (una regla de negocio mal entendida)."},
             "errores": ["Reconciliar un cálculo contra sí mismo", "Creer que cuadrar demuestra que la regla de negocio es correcta"],
             "repreguntas": ["¿Qué error NO detectaría tu reconciliación?", "¿Quién valida que «ingreso» incluye lo que Marta cree?"]},
            {"id": "P5-06", "proyectos": [5], "tipo": "tradeoff",
             "es": "Elegiste transformar en tu motor. Convénceme de que fue la mejor opción y dime cuándo cambiarías de opinión.",
             "en": "You chose to transform in your engine. Convince me it was the best option and tell me when you'd change your mind.",
             "intencion": "Evalúa el **trade-off** de dónde transformar con números propios y reconocimiento de límites.",
             "anclas": {1: "«Es la que conocía» o «la más moderna».", 2: "Menciona ventajas generales sin números ni alternativas.", 3: "Compara las tres con sus medidas (tiempo, costo, pasos de reproceso, piezas) y reconoce desventajas de la suya.", 4: "Además define señales concretas de cambio (volumen, número de consumidores, latencia) y el costo de migrar."},
             "errores": ["Defender la opción por apego", "Comparar con opciones que no entiende"],
             "repreguntas": ["¿Qué cambia con 100 veces más pedidos?", "¿Qué haría distinto con 50 analistas consultando?"]},
            {"id": "P5-07", "proyectos": [5], "tipo": "escenario",
             "es": "Son las 3 a.m., el DAG falló y quien está de guardia no conoce tu código. ¿Qué tiene que poder hacer con tu runbook?",
             "en": "It's 3 a.m., the DAG failed, and the on-call person doesn't know your code. What must they be able to do with your runbook?",
             "intencion": "Evalúa pensamiento **operativo**: síntoma, confirmación, arreglo, reproceso y escalamiento.",
             "anclas": {1: "«Miraría los logs».", 2: "Lista incidentes, pero sin comandos ni forma de confirmar la causa.", 3: "Describe incidente por incidente con síntoma, comando de confirmación, arreglo y reproceso exactos; cómo medir el SLA y cuándo escalar.", 4: "Además prioriza (¿se arregla ahora o en la mañana?), propone alertas que apunten al runbook y un postmortem tras cada incidente."},
             "errores": ["Runbook que presupone conocer el código", "Olvidar el reproceso después del arreglo"],
             "repreguntas": ["¿Qué hiciste cuando probaste tu runbook y te falló?", "¿Cómo sabe la persona que el arreglo funcionó?"]},
            {"id": "P5-08", "proyectos": [5], "tipo": "concepto",
             "es": "Resolviste dos conflictos de Git, uno con merge y otro con rebase. ¿Qué diferencia viste en la historia y cuándo **no** harías rebase?",
             "en": "You resolved two Git conflicts, one with merge and one with rebase. What difference did you see in the history, and when would you NOT rebase?",
             "intencion": "Evalúa comprensión real de **merge vs rebase** y de seguridad al reescribir la historia.",
             "anclas": {1: "«Los dos juntan ramas».", 2: "Sabe que rebase hace la historia lineal, pero no el riesgo de reescribirla.", 3: "Explica merge (conserva la bifurcación con un commit de unión) vs rebase (reaplica commits encima, historia lineal) y que no se hace rebase de commits ya compartidos.", 4: "Además explica `squash` en PRs, `push --force-with-lease`, y cómo decide una política de equipo."},
             "errores": ["Hacer rebase de ramas compartidas", "Resolver un conflicto aceptando una versión sin leer la otra"],
             "repreguntas": ["¿Qué hace `--force-with-lease`?", "¿Por qué `squash` hace `main` más legible y qué se pierde?"]},
            {"id": "P5-09", "proyectos": [5], "tipo": "conducta",
             "es": "Supón que revisas un Pull Request de una compañera: ¿qué miras primero y cómo das tu comentario?",
             "en": "Suppose you're reviewing a colleague's Pull Request: what do you look at first, and how do you phrase your feedback?",
             "intencion": "Evalúa **code review**: criterio técnico y comunicación respetuosa y accionable.",
             "anclas": {1: "«Miro que compile».", 2: "Revisa estilo y errores obvios; comentarios vagos.", 3: "Parte de qué cambia y por qué; revisa idempotencia, secretos, datos en el diff, pruebas y riesgos; comenta con ejemplos y preguntas.", 4: "Además distingue bloqueante de sugerencia, valora lo bueno, y propone automatizar lo repetible."},
             "errores": ["Aprobar sin leer", "Comentar sobre la persona en vez del código"],
             "repreguntas": ["¿Qué comentaron en tus PRs y qué cambió por eso?", "¿Cuándo pedirías cambios y cuándo solo sugerirías?"]},
            {"id": "P5-10", "proyectos": [5], "tipo": "diseno",
             "es": "El correo del cliente es un dato personal. ¿Qué hiciste con él y qué más cambiarías para producción?",
             "en": "A customer's email is personal data. What did you do with it, and what else would you change for production?",
             "intencion": "Evalúa conciencia de **PII**, minimización y seguridad de credenciales.",
             "anclas": {1: "«No lo pensé» o «es sintético, da igual».", 2: "Sabe que es sensible, pero lo dejó en claro o no puede explicar la huella.", 3: "Explica que curated guarda una huella (hash), que raw conserva el original con acceso limitado, y que el mart no lo necesita; menciona mínimo privilegio y secretos fuera del repo.", 4: "Además habla de derecho al olvido, retención, cifrado, sal en el hash, y control de acceso por columna."},
             "errores": ["Creer que un hash simple es anonimato absoluto", "Dejar el dato personal en el mart «por si acaso»"],
             "repreguntas": ["¿Qué pasa si un cliente pide que borres sus datos?", "¿Quién puede leer `raw/`?"]},
            {"id": "P5-11", "proyectos": [5], "tipo": "tradeoff",
             "es": "¿Cuánto costó realmente tu misión, en qué se fue y qué te daría una sorpresa en la factura?",
             "en": "How much did your project actually cost, where did it go, and what could surprise you on the bill?",
             "intencion": "Evalúa **FinOps práctico** y disciplina de teardown.",
             "anclas": {1: "«Casi nada».", 2: "Da una cifra, pero no sabe de dónde sale ni la comprobó.", 3: "Desglosa por servicio (S3, Athena o créditos de Snowflake), lo respalda con Cost Explorer o la consola, y menciona el riesgo de lo que se queda encendido.", 4: "Además proyecta el costo con más volumen, identifica el mayor riesgo (warehouse sin suspender, Airflow olvidado) y define controles preventivos."},
             "errores": ["Olvidar el costo de lo que se queda encendido", "Confiar solo en créditos sin ver el costo bruto"],
             "repreguntas": ["¿Cómo comprobaste que el warehouse no sigue encendido?", "¿Qué alarma pondrías?"]},
            {"id": "P5-12", "proyectos": [5], "tipo": "escenario",
             "es": "Los pedidos se multiplican por cien y el negocio quiere el reporte cada hora. ¿Qué se rompe primero y qué cambias?",
             "en": "Orders grow a hundredfold and the business wants the report hourly. What breaks first and what do you change?",
             "intencion": "Evalúa razonamiento de **escala y frescura** sin sobre-ingeniería.",
             "anclas": {1: "«Compraría más máquina».", 2: "Menciona particionar o paralelizar sin concretar.", 3: "Identifica cuellos reales (ingesta de la API, tamaño de lote, cómputo de la transformación, concurrencia del DAG), propone cambios proporcionales y cuestiona si «cada hora» es necesario.", 4: "Además calcula el costo del nuevo diseño, define la frescura esperada con el negocio y cuándo pasaría a streaming."},
             "errores": ["Pasar a streaming sin preguntar si hace falta", "No medir antes de cambiar"],
             "repreguntas": ["¿Qué medirías primero?", "¿Cómo cambia tu reconciliación?"]},
        ],
        "cartas": [
            {"titulo": "Columna renombrada", "giro": "El proveedor renombra `unit_price` a `price` desde mañana.", "pregunta": "¿Qué ve tu equipo mañana a las 07:00 y qué haces antes de que lo note Marta?", "buscar": "Rechazo del lote en la puerta de calidad, alerta, no publicar, contrato versionado, comunicación con el proveedor, reproceso."},
            {"titulo": "Pedidos tardíos", "giro": "Llegan pedidos del lote de la semana del 2024-01-08 dentro del archivo del lote 2024-01-15.", "pregunta": "¿Dónde caen en tu pipeline y qué número cambia?", "buscar": "Regla de fecha (cuarentena), reproceso del día afectado, política con el negocio, riesgo de reporte publicado desactualizado."},
            {"titulo": "La API cambió la paginación", "giro": "La API ahora devuelve 20 clientes por página y el campo `next` se llama `next_page`.", "pregunta": "¿Cómo falla tu ingesta y cómo te enteras?", "buscar": "Error claro en la ingesta, validación de forma de respuesta, reintentos que no esconden el cambio, contrato de la API."},
            {"titulo": "Token vencido a las 6", "giro": "El DAG corre a las 06:00 y la sesión SSO del perfil admin venció a las 05:00.", "pregunta": "¿Qué ocurre, qué dice el runbook y cómo evitarías que dependa de una sesión humana?", "buscar": "Fallo de `ingestar` con credenciales, reintentos inútiles, rol de máquina o credenciales de servicio, alerta, reproceso."},
            {"titulo": "Devoluciones restan", "giro": "El negocio decide que los pedidos reembolsados deben restar del ingreso del día en que se reembolsan.", "pregunta": "¿Qué cambia en tu contrato, tu mart y tu reconciliación?", "buscar": "Nueva regla, dimensión de tiempo de la devolución, reproceso histórico, reconciliación que ya no sirve tal cual."},
            {"titulo": "Cada hora", "giro": "Marta quiere el reporte cada hora.", "pregunta": "¿Qué cambia en tu diseño y qué costo trae?", "buscar": "Preguntar si hace falta; micro-batch; idempotencia por hora; costo del motor encendido (Snowflake) o por consulta (Athena); alertas."},
            {"titulo": "El warehouse que no se suspendió", "giro": "Alguien dejó el warehouse de Snowflake encendido todo el fin de semana.", "pregunta": "¿Qué factura esperas y qué controles pones?", "buscar": "XSMALL ≈ 1 crédito/h; auto-suspend; resource monitor; revisión de costos; teardown el mismo día."},
        ],
        "clave": [
            {"titulo": "Cómo verificar sin cifras fijas (identidades)", "md": """Los datos los genera la Data Factory de la M04 (semilla elegida por el estudiante; la guía sugiere `--seed 42 --orders 8000 --customers 1000 --products 100 --days 28 --rate 0.003`). Si usó esos parámetros, las cifras **esperadas** están en su `MANIFEST.json`; si no, hay otras. Verifica **identidades** y contrasta con su manifiesto:

- **Calidad:** `filas_entrada = filas_validas + filas_cuarentena` en cada tabla, y, sumando los 4 lotes (el 4.º con `--contrato-v2`) y usando la tabla de correspondencias, los motivos y las correcciones **coinciden con su `MANIFEST.json`** (`expected.orders`).
- **Idempotencia:** dos corridas del mismo lote dejan `raw/` con las mismas fechas de modificación y el mismo `cksum` del CSV del mart.
- **Manifiesto:** suma de `filas_entrada` de los 4 lotes = `expected.orders.raw_rows`; suma de `filas_validas` = `curated_rows`; motivos = `quarantine_by_reason` (con la tabla de correspondencias); `corregidas` = `fixed`; suma de `importe_total_centavos` ÷ 100 = `curated_amount_sum`.
- **Reconciliación:** `sum(revenue_cents)` del mart = `sum(quantity × unit_price_cents)` de curated para pedidos `paid` y `shipped`; `sum(orders)` del mart = filas de curated.
- **Lote roto (2024-01-22, `schema_drift`):** `quality.py` termina en código 3 con `amount` faltante y `total_amount`/`channel` como columnas nuevas; existe `reports/dt=.../quality.json` y **no** hay `curated/.../dt=...`.
- **DAG tras el backfill:** 3 ejecuciones verdes y 1 roja; el lote roto falla en `calidad`; `reportar` y `transformar` en `upstream_failed`; `alertas.log` con una línea por falla definitiva."""},
            {"titulo": "Contrato de referencia y motivos de cuarentena", "md": """El estudiante usa la Data Factory real de la M04 (`delab_factory.py`). Si cambió parámetros (semilla, tamaño, tasa), acéptalo si su `MANIFEST.json` lo respalda. Correspondencia con el manifiesto: `null_customer_id`→`cliente_nulo`, `null_product_id`→`producto_nulo`, `orphan_*`→`*_huerfano`, `date_impossible`→`fecha_invalida`, `date_out_of_range`→`fecha_fuera_de_rango`, `amount_text`+`amount_negative`→`importe_invalido`, `amount_mismatch`→`importe_no_cuadra`, `dup_exact`+`dup_near`→`pedido_duplicado`; `date_format_mixed` y `status_dirty` son correcciones.

- **Pedidos:** `order_id, customer_id, product_id, order_ts, quantity, unit_price, amount, status`. Motivos (gana la **primera** regla que falla, en este orden): `pedido_id_nulo`, `pedido_duplicado`, `cliente_nulo`, `cliente_huerfano`, `producto_nulo`, `producto_huerfano`, `cantidad_invalida`, `precio_invalido`, `fecha_invalida`, `fecha_fuera_de_rango`, `importe_invalido`, `importe_no_cuadra`, `estado_invalido`. Se **corrigen** (no se apartan): fecha `DD/MM/AAAA HH:MM` y estado con mayúsculas o espacios. Un duplicado cuenta una vez (se conserva la primera aparición).
- **Clientes:** `customer_id, name, email, country, signup_date`. Motivos: `cliente_id_nulo`, `cliente_duplicado`, `correo_invalido`, `pais_invalido`, `alta_invalida`. El correo se guarda como huella (SHA-256 en minúsculas).
- **Catálogo:** `product_id, name, category, list_price`. Motivos: `producto_id_nulo`, `producto_duplicado`, `categoria_nula`, `precio_invalido`.
- **Dinero en centavos enteros**; ingreso = `paid` + `shipped`; `refunded` y `cancelled` se cuentan aparte.
- Un duplicado cuenta **una sola vez** como `pedido_duplicado` (la primera aparición se conserva)."""},
            {"titulo": "Lo que debe ver en cada punto", "md": """- **Ingesta, segunda corrida:** `omitido` ×3 y fechas de S3 sin cambios. Con la «API» apagada: varios intentos con espera creciente y un error final legible.
- **Calidad:** informe con `estado: aceptado` y `motivos` por tabla; `rejected.jsonl` con `_motivo`.
- **Transformación:** una fila de mart por categoría y país; el `cksum` no cambia al repetir.
- **Reporte:** seis cuentas con ✔; si el estudiante altera el CSV, ✘ y código de salida 3, y **no** se sube a `reports/`.
- **Airflow:** `Rendered Template` muestra la fecha del día; calidad y reporte con `retries=0`; ingesta y transformación con 2 reintentos.
- **Git:** historia de `main` legible (un commit por PR por el *squash*), y su explicación de la «burbuja» del merge frente a la línea recta del rebase."""},
            {"titulo": "Costos orientativos (derivados de las tarifas de lista; NO medidos)", "md": """Confirma los precios vigentes en las páginas oficiales.
- **S3:** centavos al mes con estos volúmenes.
- **Athena (A):** ≈ 5 USD por TB escaneado con **mínimo de 10 MB por consulta** → ≈ 0,00005 USD por sentencia; unas 6 sentencias por lote × 4 lotes ≈ unas décimas de centavo, más los reintentos de práctica.
- **Snowflake (B):** XSMALL = **1 crédito por hora**, facturado por segundo con **mínimo de 60 s** cada vez que reanuda; una corrida de 1–2 min ≈ 0,02–0,04 créditos. El riesgo es **dejarlo encendido**: ≈ 24 créditos por día.
- **Python (C):** sin costo adicional.
- **Airflow:** local, sin costo.
- Rango del mapa: ≈ 0,10–0,50 USD."""},
            {"titulo": "Trampas conocidas de esta misión", "md": """- **Fecha lógica en Airflow 3:** con `schedule` por cron, la fecha lógica puede ser la del **disparo** y no el día de datos anterior; en manuales puede variar. Por eso el estudiante verifica `{{ ds }}` en *Rendered Template*. Si el DAG procesa el día equivocado, **es un hallazgo**, no un error del estudiante.
- **Permisos:** Iceberg con Athena necesita permisos de Glue (`UpdateTable`) y de escritura en `iceberg/`; un `AccessDenied` bien leído y resuelto con el mínimo cambio es **buena señal**.
- **Credenciales:** el perfil usa una sesión SSO humana: vence. Es el incidente del simulacro. Lo ideal para producción es una identidad de máquina; no se exige aquí.
- **Reportes viejos:** si un día es rechazado en una segunda corrida, el `curated/` de una corrida anterior (si existió) **sigue ahí**; el DAG se detiene en calidad, pero conviene que el estudiante lo note.
- **Puerto 8000** ocupado, o la «API» cerrada: causa típica de fallos en `ingestar`.
- **Snowflake B:** la llave privada **nunca** debe estar en el repositorio; el `ALTER USER` pide la clave pública **sin** las líneas BEGIN/END; la identificación de la cuenta es `ORGANIZACION-CUENTA`.
- **Windows:** Airflow solo corre dentro de WSL2.
- **Git:** `git commit -am` no incluye archivos nuevos; no hacer rebase de ramas ya subidas."""},
            {"titulo": "Suposiciones sobre lo que viene de otras misiones", "md": """Esta guía se escribió **sin ejecutar nada** y asume: (M04) una Data Factory con semilla fija que deja `orders/orders_part_NN.csv` (uno por semana), `customers/customers_page_NNN.json`, `products/products.parquet` y `MANIFEST.json`; (M03) Airflow 3 ya instalado y un comando de arranque que el estudiante anotó; (M02, solo opción B) una *storage integration* y una cuenta de prueba activa. Si algo de eso no coincide, **pide al estudiante que explique su adaptación** y evalúa si es coherente."""},
        ],
        "soluciones": [
            {"titulo": "Dónde transformar", "d": "- **A (Athena + Iceberg):** natural si el dato ya vive en S3 y se quiere pagar por consulta; `DELETE`+`INSERT`/`MERGE` por día.\n- **B (Snowflake):** buena si hay muchos consumidores SQL y se acepta operar otra plataforma y su costo por tiempo.\n- **C (Python):** válida y simple a esta escala; limitada por la máquina y sin historia de dimensiones.\n- **No es válido:** elegir sin comparar, o construir una opción distinta a la del ADR sin explicarlo."},
            {"titulo": "Idempotencia por día", "d": "- Clave de S3 determinística por día + huella por contenido (referencia).\n- `DELETE` + `INSERT` o `MERGE` por partición en el motor (referencia).\n- Escribir el mart con la misma clave `dt=` sobrescribiendo (C).\n- **No es válido:** `INSERT` sin borrar antes; claves con la fecha de ejecución."},
            {"titulo": "La «API» de clientes", "d": "- Páginas JSON servidas con `http.server` (referencia): cero dependencias nuevas.\n- Un servidor propio con un framework web: válido, más piezas.\n- Leer los archivos directamente: válido, pero **no** practica paginación ni reintentos de red."},
            {"titulo": "Política de calidad", "d": "- Estructura rota → rechazar lote; fila rota → cuarentena; umbral → rechazar (referencia).\n- Marcar con bandera y dejar pasar: válido si el negocio lo acepta y hay métrica.\n- **No es válido:** borrar sin rastro; no reconciliar con el manifiesto."},
            {"titulo": "Merge vs rebase", "d": "- Merge para integrar ramas compartidas (seguro, conserva el contexto).\n- Rebase para limpiar una rama local antes de compartirla (historia lineal).\n- Squash al mezclar un PR: `main` legible, a costa de perder los commits intermedios."},
        ],
        "referencia": [
            {"archivo": "ingest_ecommerce.py", "lang": "python", "code": ref("ingest_ecommerce.py")},
            {"archivo": "quality.py", "lang": "python", "code": ref("quality.py")},
            {"archivo": "transform_polars.py", "lang": "python", "code": ref("transform_polars.py")},
            {"archivo": "transform_athena.py", "lang": "python", "code": ATHENA_RUN},
            {"archivo": "transform_snowflake.py", "lang": "python", "code": SNOW_RUN},
            {"archivo": "report.py", "lang": "python", "code": REPORT},
            {"archivo": "dags/ecommerce_semanal.py", "lang": "python", "code": ref("dags/ecommerce_semanal.py")},
            {"archivo": "policy_base.json", "lang": "json", "code": POLICY_BASE},
            {"archivo": "policy_athena.json", "lang": "json", "code": POLICY_ATHENA},
            {"archivo": "sql/athena/01_setup.sql", "lang": "sql", "code": ATHENA_SETUP},
            {"archivo": "sql/athena/02_daily.sql", "lang": "sql", "code": SOLO_PARA_COMPARAR["athena_daily"]},
            {"archivo": "sql/snowflake/01_setup.sql", "lang": "sql", "code": SNOW_SETUP},
            {"archivo": "sql/snowflake/02_daily.sql", "lang": "sql", "code": SOLO_PARA_COMPARAR["snow_daily"]},
        ],
        "pistas": [
            "**Antes de que construya:** revisa su PR de diseño. Dale luz verde **por escrito** solo si el diseño tiene las nueve secciones, una política de calidad con razones y un SLA medible. Si es flojo, pide rehacerlo: es la parte que más enseña.",
            "Empieza con: «cuéntame tu diseño sin mirar el código». Después: «¿qué cambió y por qué?». Si no cambió nada, pregunta qué hubiera salido distinto con más datos.",
            "Pídele correr la ingesta **dos veces en vivo** y abrir su `quality.json` del lote roto. Verifica la identidad `entrada = válidas + cuarentena` y compara con su manifiesto.",
            "Mira el **grid** de Airflow y su `alertas.log`. Pregunta por qué calidad y reporte no reintentan. Si no distingue lo que mejora con un reintento de lo que no, profundiza ahí.",
            "Pídele resolver el incidente de credenciales vencidas **usando solo su runbook**. Observa qué le falta; esa es la nota del criterio c7.",
            "En GitHub abre `Pull requests → Closed`: cuenta los PRs, lee un par de descripciones y comentarios. Pídele explicar la «burbuja» de su merge frente a la línea recta de su rebase.",
            "Cartas recomendadas: **Columna renombrada** (une contrato, calidad y operación) y **Cada hora** (une diseño, costo y escala). Si hizo B: **El warehouse que no se suspendió**.",
            "Para el teardown, pide ver S3, Athena (workgroup y Glue), IAM y, si hizo B, Snowflake (base y warehouse) y que borró la llave privada.",
        ],
    },
}
