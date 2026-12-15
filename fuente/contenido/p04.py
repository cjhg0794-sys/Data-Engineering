# -*- coding: utf-8 -*-
"""Misión 04 · El archivo que miente (calidad de datos, cuarentena y Data Factory v1)."""
from pathlib import Path

REF = Path(__file__).resolve().parent.parent / "referencia" / "p04"


def ref(rel):
    return (REF / rel).read_text(encoding="utf-8").rstrip("\n")


POLICY = ref("policy.json")
FACTORY_SKEL = ref("delab_factory_skeleton.py")
VALIDATE_SKEL = ref("validate_skeleton.py")
RECONCILE = ref("reconcile.py")
SQL_RAW = ref("sql/01_raw_tables.sql")
SQL_PROFILE_SKEL = ref("sql/02_profile_skeleton.sql")
SQL_CURATED = ref("sql/03_curated_quarantine.sql")
SQL_RECON_SKEL = ref("sql/04_reconcile_skeleton.sql")

# ---------------------------------------------------------------------------- comandos
SH_ARRANQUE = r'''cd ~/de-lab                       # tu carpeta de trabajo (la creaste en la Sala de máquinas)
aws sso login --profile admin     # se abre el navegador: confirma el inicio de sesión
export AWS_PROFILE=admin          # esta terminal usará el perfil admin (se olvida al cerrarla)
aws sts get-caller-identity       # debe mostrar tu cuenta; si falla, repite el login'''

SH_CARPETAS = r'''cd ~/de-lab
mkdir -p misiones/p04/docs factory    # -p crea las carpetas intermedias; factory/ vive FUERA de la misión: la reutilizarás
cd misiones/p04                       # desde aquí trabajas toda la misión'''

SH_PROYECTO = r'''cd ~/de-lab/misiones/p04
uv init --bare                         # solo crea pyproject.toml
uv add pyarrow                         # la única librería externa de la misión (leer y escribir Parquet)
mkdir -p data sql                      # data/ ya está en tu .gitignore
printf 'DELAB_BUCKET=TU-BUCKET\nAWS_PROFILE=delab-p04\n' > .env     # .env también está en tu .gitignore
set -a; source .env; set +a            # carga las variables en esta terminal
echo $DELAB_BUCKET $AWS_PROFILE'''

SH_PERFIL_TEST = r'''# Necesitas la sesión del Arranque. Si ves "Token has expired": aws sso login --profile admin
aws sts get-caller-identity --profile delab-p04          # debe mostrar assumed-role/delab-p04-role
aws s3 ls s3://TU-BUCKET/ --profile delab-p04            # vacío, pero sin error
aws s3 ls --profile delab-p04                            # ¡debe FALLAR con AccessDenied! ¿por qué?'''

INI_PERFIL = r'''[profile delab-p04]
role_arn = arn:aws:iam::TU_CUENTA:role/delab-p04-role
source_profile = admin
region = us-east-1'''

SH_FACTORY_RUN = r'''cd ~/de-lab/misiones/p04
set -a; source .env; set +a
uv run python ../../factory/delab_factory.py generate --out data/raw
uv run python ../../factory/delab_factory.py generate --out data/raw2      # la misma orden, otra carpeta
uv run python ../../factory/delab_factory.py generate --out data/clean --defects none   # la versión SIN defectos
uv run python ../../factory/delab_factory.py generate --out data/otra --seed 43          # otra semilla
ls data/raw data/raw/orders'''

SH_FACTORY_COMMIT = r'''cd ~/de-lab
git add factory && git status      # solo debe aparecer factory/delab_factory.py
git commit -m "Data Factory v1: datos de ventas con defectos controlados y manifiesto"
git push'''

SH_PERFIL_ARCHIVOS = r'''cd ~/de-lab/misiones/p04
wc -l data/raw/orders/*.csv                       # líneas por archivo (cada una incluye el encabezado)
head -n 1 data/raw/orders/*.csv                   # el encabezado de CADA archivo: ¿son iguales?
head -n 4 data/raw/orders/orders_part_01.csv      # un vistazo a las filas'''

SH_PERFIL_COLUMNAS = r'''# cut -d, -f2 = "separa por comas y dame la columna 2". grep -c cuenta las líneas que cumplen.
cut -d, -f2 data/raw/orders/orders_part_01.csv | grep -c '^$'                       # customer_id vacío
cut -d, -f8 data/raw/orders/orders_part_01.csv | sort | uniq -c | sort -rn          # valores distintos de status y cuántas veces
cut -d, -f4 data/raw/orders/orders_part_01.csv | grep -v -E '^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}$' | head   # fechas SIN forma ISO
cut -d, -f7 data/raw/orders/orders_part_01.csv | grep -v -E '^-?[0-9]+\.[0-9]{2}$' | head                                      # importes que no parecen dinero
cut -d, -f1 data/raw/orders/*.csv | grep -v '^order_id$' | sort | uniq -d | wc -l   # order_id repetidos entre TODOS los archivos'''

SH_PERFIL_JQ = r'''jq '{page, pages, total, filas: (.data | length)}' data/raw/customers/customers_page_001.json
jq -r '.data[] | select(.email == null) | .customer_id' data/raw/customers/*.json | wc -l       # clientes sin email
jq -r '.data[].customer_id' data/raw/customers/*.json | sort | uniq -d | wc -l                  # customer_id repetidos'''

SH_SUBIR_RAW = r'''cd ~/de-lab/misiones/p04
set -a; source .env; set +a
aws s3 sync data/raw/orders    s3://$DELAB_BUCKET/raw/orders/        # sync copia solo lo que falta o cambió
aws s3 sync data/raw/customers s3://$DELAB_BUCKET/raw/customers/
aws s3 sync data/raw/products  s3://$DELAB_BUCKET/raw/products/
aws s3 ls s3://$DELAB_BUCKET/raw/ --recursive --human-readable --summarize     # MANIFEST.json NO se sube: es la hoja de respuestas'''

SH_VALIDAR = r'''cd ~/de-lab/misiones/p04
set -a; source .env; set +a
uv run python validate.py --raw data/clean --out data/out_clean --start 2024-01-01 --end 2024-02-01
echo "código de salida: $?"        # $? guarda el código de salida del último comando
uv run python validate.py --raw data/raw --out data/out --start 2024-01-01 --end 2024-02-01
echo "código de salida: $?"'''

SH_FRENO = r'''uv run python validate.py --raw data/raw --out data/out_freno --start 2024-01-01 --end 2024-02-01 --max-bad-pct 3
echo "código de salida: $?"        # ¿se publicó algo? ls data/out_freno'''

SH_CUARENTENA = r'''ls -l data/out/curated data/out/quarantine
head -n 3 data/out/quarantine/orders.jsonl
jq -r '.reason' data/out/quarantine/orders.jsonl | sort | uniq -c | sort -rn     # motivos de la cuarentena, con jq y pipes'''

SH_SUBIR_CAPAS = r'''cd ~/de-lab/misiones/p04
set -a; source .env; set +a
# --delete borra del destino lo que ya no existe en el origen: así S3 queda IGUAL a tu carpeta local (idempotente).
aws s3 sync data/out/curated    s3://$DELAB_BUCKET/curated/orders/    --delete
aws s3 sync data/out/quarantine s3://$DELAB_BUCKET/quarantine/orders/ --delete
aws s3 ls s3://$DELAB_BUCKET/ --recursive --human-readable --summarize'''

SH_SCHEMA_PQ = r'''uv run python -c "import pyarrow.parquet as pq; print(pq.read_schema('data/out/curated/orders.parquet'))"'''

SH_RECONCILE = r'''uv run python reconcile.py --manifest data/raw/MANIFEST.json --report data/out/report.json
echo "código de salida: $?"'''

SH_MODOS = r'''cd ~/de-lab/misiones/p04
set -a; source .env; set +a
for modo in fail quarantine flag; do
  uv run python validate.py --raw data/raw --out data/out_$modo --start 2024-01-01 --end 2024-02-01 --on-bad $modo
  echo "== modo $modo -> código de salida $? =="
done
jq '{mode, raw_rows, curated_rows, quarantine_rows, flagged_rows, curated_amount_sum, bad_pct, exit_code}' data/out_*/report.json'''

SH_CAOS_PREP = r'''cd ~/de-lab/misiones/p04
mkdir -p data/chaos
cp -r data/raw/customers data/raw/products data/chaos/     # tus propios clientes y productos (mismos ids que el archivo del caos)
ls data/chaos/orders                                       # debe listar los orders_part_*.csv de tu evaluador'''

SH_CAOS_RUN = r'''set -a; source .env; set +a
uv run python validate.py --raw data/chaos --out data/out_chaos --start 2024-02-01 --end 2024-03-01
echo "código de salida: $?"'''

ADR = r'''# ADR-001 · ¿Qué hacemos con una fila mala?
- **Estado:** aceptada · **Fecha:** AAAA-MM-DD

## Contexto
(Qué datos llegan, quién los consume, qué pasa si un número está mal, cuánto rechazo es normal.)

## Opciones consideradas
- **A · Fallar todo el lote (fail fast).** …
- **B · Apartar la fila a cuarentena y seguir (con freno).** …
- **C · Marcar la fila y dejarla pasar.** …

## Decisión
Elijo **X** porque …  (usa tus números: filas apartadas, % de rechazo, importe que cambia, código de salida)

## Consecuencias
- (+) …
- (−) …

## Cuándo la revisaría
Cambiaría a **Y** si …  (porcentaje de rechazo, un consumidor nuevo, un requisito de auditoría)'''

# ---------------------------------------------------------------------------- pistas (3 niveles)
H_RNG = (
    r'''**TODO 1.** Un `random.Random(...)` acepta una semilla, y esa semilla puede ser un **texto**. ¿Cómo combinas la semilla numérica y el nombre de la tabla en un solo texto?''',
    r'''Una f-string con la semilla, una barra y el nombre. Así `products` y `orders` tienen cada uno su propia secuencia: cambiar los pedidos no mueve los productos.''',
    r'''```python archivo
return random.Random(f"{seed}/{name}")
```''',
)
H_PICKER = (
    r'''**TODO 2.** `self.order` ya es una lista de posiciones mezcladas y `self.pos` dice por dónde vas. Cada llamada a `take` debe entregar la **siguiente rebanada** y avanzar.''',
    r'''Una rebanada es `self.order[self.pos : self.pos + k]`. Después suma `k` a `self.pos`. Devuélvela con `sorted(...)` para que el manifiesto salga en orden.''',
    r'''```python archivo
if self.pos + k > len(self.order):
    raise SystemExit("No hay filas suficientes para repartir tantos defectos: baja --rate o sube las filas.")
chosen = sorted(self.order[self.pos:self.pos + k])
self.pos += k
return chosen
```''',
)
H_DATES = (
    r'''**TODOS 3 y 4.** Para repartir tres clases «por turnos» usa `enumerate` y el resto de dividir: `n % 3`. Para trocear `'2024-01-15T13:45:09'` mira `split('T')`.''',
    r'''TODO 3: reemplaza solo la parte que quieres romper (mes y día, mes, u hora) y deja el resto igual. TODO 4: lee con `datetime.strptime(texto, TS_FMT)`, resta o suma un `timedelta(days=...)` y escribe con `strftime(TS_FMT)`.''',
    r'''```python archivo
# TODO 4 (el corazón)
dt = datetime.strptime(rows[i]["order_ts"], TS_FMT)
shift = timedelta(days=ctx["days"] + rng.randint(30, 300))
moved = dt - shift if n % 2 == 0 else dt + shift
rows[i]["order_ts"] = moved.strftime(TS_FMT)
```''',
)
H_AMOUNTS = (
    r'''**TODOS 5 y 6.** El importe es **texto**. 5a: tres formas de «no es un número» por turnos (`n % 3`). 5b: ¿cómo vuelves negativo un texto positivo sin convertirlo a número? 6: `ctx["cents"][i]` guarda los centavos originales.''',
    r'''5b: basta con pegar un `"-"` delante. 6: `money(...)` convierte centavos enteros en texto con dos decimales; súmale `rng.randint(1, 5000)` al original para que quede distinto y positivo.''',
    r'''```python archivo
rows[i]["amount"] = [f"{amount} USD", "N/A", f"${amount}"][n % 3]      # 5a (con amount = rows[i]["amount"])
rows[i]["amount"] = "-" + rows[i]["amount"]                            # 5b
rows[i]["amount"] = money(ctx["cents"][i] + rng.randint(1, 5000))      # 6
```''',
)
H_COPIES = (
    r'''**TODO 7.** Copiar un `dict` con `=` **no** lo copia: dos nombres apuntan al mismo objeto. `dict(fila)` sí hace una copia nueva. Las copias se acumulan en la lista `extras`.''',
    r'''`dup_exact`: una copia idéntica por cada posición de `idx`. `dup_near`: lo mismo, pero a la copia le cambias `order_ts` (lee, suma `timedelta(minutes=rng.randint(1, 5))` y vuelve a escribir).''',
    r'''```python archivo
if name == "dup_exact":
    extras += [dict(rows[i]) for i in idx]
elif name == "dup_near":
    for i in idx:
        copy = dict(rows[i])
        dt = datetime.strptime(copy["order_ts"], TS_FMT) + timedelta(minutes=rng.randint(1, 5))
        copy["order_ts"] = dt.strftime(TS_FMT)
        extras.append(copy)
```''',
)
H_EXPECTED = (
    r'''**TODO 8.** Tienes las listas `ids_o` (los `order_id` de cada defecto) y `pos_o` (sus posiciones). `DEFECTS[nombre][1]` te dice si un defecto es `bad`, `fixable`, `added` o `file`. Solo los `bad` y los dos duplicados terminan en cuarentena.''',
    r'''`by_reason` = tamaño de cada lista de `ids_o` para esos defectos. `curated_cents` = suma de `cents[i]` de las posiciones que **no** están en ningún defecto `bad` (un `set` de posiciones malas responde rápido a «¿está i?»). Las copias no suman y los `fixable` sí se quedan.''',
    r'''```python archivo
bad_names = [n for n in ids_o if DEFECTS[n][1] == "bad"]
by_reason = {n: len(ids_o[n]) for n in bad_names}
for n in ("dup_exact", "dup_near"):
    if n in ids_o:
        by_reason[n] = len(ids_o[n])
quarantine_rows = sum(by_reason.values())
bad_index = {i for n in bad_names for i in pos_o[n]}
curated_cents = sum(c for i, c in enumerate(cents) if i not in bad_index)
fixed = {n: len(ids_o[n]) for n in ("date_format_mixed", "status_dirty") if n in ids_o}
```''',
)
H_R_VACIOS = (
    r'''**TODOS 1 y 4.** Un texto vacío o de solo espacios es «falso» después de `strip()`: `if not texto.strip():`. Para el estado, normaliza y **compara con el original**.''',
    r'''`check_status`: `status = row["status"].strip().lower()`. Si `status != row["status"]`, la fila se puede arreglar: añade `"status_dirty"` a la lista `fixes` (se pasa por referencia, así que `fixes.append(...)` la cambia fuera de la función). Si no está en `STATUSES`: `raise RowError("status_unknown", ...)`.''',
    r'''```python archivo
def check_keys(row):
    if not row["customer_id"].strip():
        raise RowError("null_customer_id", "customer_id vacío")
    if not row["product_id"].strip():
        raise RowError("null_product_id", "product_id vacío")
```''',
)
H_R_FECHA = (
    r'''**TODO 2.** `parse_ts` ya te devuelve `(fecha, formato)` o `(None, None)`. El formato te dice si venía en ISO o en el del proveedor.''',
    r'''La ventana es **semiabierta**: `start <= dt < end` (el día `end` no entra). Si `dt` es `None`, es `date_impossible`; si está fuera de la ventana, `date_out_of_range`; si el formato era `TS_VENDOR`, arregla y sigue.''',
    r'''```python archivo
dt, fmt = parse_ts(row["order_ts"])
if dt is None:
    raise RowError("date_impossible", row["order_ts"])
if not (start <= dt < end):
    raise RowError("date_out_of_range", row["order_ts"])
if fmt == TS_VENDOR:
    fixes.append("date_format_mixed")
return dt
```''',
)
H_R_IMPORTE = (
    r'''**TODO 3.** El **orden** importa: si el importe ni siquiera es un número no puedes preguntar si es negativo. Y nunca uses `float` con dinero: `Decimal`.''',
    r'''`parse_money` devuelve un `Decimal` o `None`. Para la cantidad usa `int(...)` dentro de `try/except ValueError`. Al final compara `qty * unit` con `amount`: los `Decimal` se comparan exactamente.''',
    r'''```python archivo
amount = parse_money(row["amount"])
if amount is None:
    raise RowError("amount_text", row["amount"])
if amount < 0:
    raise RowError("amount_negative", row["amount"])
# ...quantity con int() y unit_price con parse_money()...
if qty * unit != amount:
    raise RowError("amount_mismatch", f"{qty} x {unit} != {amount}")
```''',
)
H_R_DUP = (
    r'''**TODOS 5 y 6.** Para saber si ya viste un `order_id` necesitas **memoria entre filas**: el diccionario `seen`. Las llaves foráneas se comprueban contra los conjuntos `ctx["customers"]` y `ctx["products"]`.''',
    r'''`check_duplicate`: construye la tupla de los 8 valores originales de la fila (`tuple(row[c] for c in ORDER_COLS)`). Si el id ya está en `seen`: tupla igual → `dup_exact`; tupla distinta → `dup_near`. Si no estaba, guárdala.''',
    r'''```python archivo
key = row["order_id"].strip()
fingerprint = tuple(row[c] for c in ORDER_COLS)
if key in seen:
    raise RowError("dup_exact" if seen[key] == fingerprint else "dup_near", key)
seen[key] = fingerprint
```''',
)
H_R_MODOS = (
    r'''**TODO 7.** Tres modos, cinco situaciones: la tabla del comentario es tu lista de pruebas. Piensa en tres variables: `publish_curated`, `publish_quarantine` y `code`.''',
    r'''Empieza con los valores por defecto (publica curated, sin cuarentena, código 0) y cámbialos según el modo. En `quarantine` siempre se publica la cuarentena; el **freno** solo quita curated y pone el código en 1.''',
    r'''```python archivo
publish_curated, publish_quarantine, code = True, False, 0
if args.on_bad == "fail":
    if bad:
        publish_curated, code = False, 1
elif args.on_bad == "quarantine":
    publish_quarantine = True
    if bad_pct > args.max_bad_pct:
        publish_curated, code = False, 1
```''',
)
H_SQL = (
    r'''Athena lee `raw_orders` **por posición**, no por nombre. `"$path"` es una columna oculta con la ruta del archivo: agrupa por ella para saber **dónde** pasa algo.''',
    r'''`TRY_CAST(x AS integer)` devuelve `NULL` en vez de fallar cuando no puede convertir; `count_if(condición)` cuenta las filas que la cumplen. `try(date_parse(...))` hace lo mismo con fechas.''',
    r'''```sql athena
-- P5: la tercera columna es la misma expresión del formato del proveedor, pero con IS NULL
count_if(try(date_parse(order_ts, '%Y-%m-%dT%H:%i:%s')) IS NULL
     AND try(date_parse(order_ts, '%d/%m/%Y %H:%i')) IS NULL) AS ilegibles
```''',
)
H_RECON = (
    r'''Reconciliar es contar la misma cosa **por dos caminos distintos** y comprobar que dan lo mismo. En la consulta 1, `curated` y `cuarentena` son tablas distintas de las que ya creaste.''',
    r'''Consulta 1: `delab_p04.curated_orders` y `delab_p04.quarantine_orders`. Consulta 3: la columna del importe se llama `amount`.''',
    r'''```sql athena
SELECT (SELECT count(*) FROM delab_p04.raw_orders)        AS raw,
       (SELECT count(*) FROM delab_p04.curated_orders)    AS curated,
       (SELECT count(*) FROM delab_p04.quarantine_orders) AS cuarentena;
```''',
)
H_CAOS = (
    r'''No empieces por las reglas: empieza por **mirar**. ¿Qué cambió entre este mes y el anterior? Compara por archivo: filas, promedio de importe, valores máximos, duplicados.''',
    r'''Si ninguna regla de fila protesta, la anomalía es **plausible fila por fila** pero rara en conjunto. Pregúntate: ¿cuál sería el importe típico de un pedido? ¿cuántos pedidos esperas por semana? ¿algo se repite que no debería?''',
    r'''Piensa en comprobaciones **entre tablas** y **entre archivos**: el precio de un pedido debería parecerse al del catálogo; dos archivos distintos no deberían traer las mismas filas; los encabezados no son garantía de que los valores estén en su sitio.''',
)

PROYECTO = {
    "id": "p04",
    "estudiante": {
        "meta": {
            "verificado": "2026-12-15 (redactada sin ejecutar: confirma versiones, precios y nombres de pantallas)",
            "versiones": [
                ["Datos", "**Sintéticos**: los genera tu Data Factory. No se descarga nada de ningún sitio."],
                ["Python / uv", "3.11+ · `uv` · `pyarrow` (única librería externa; el resto es la biblioteca estándar de Python)"],
                ["AWS CLI", "v2 · perfil `delab-p04` (rol de mínimo privilegio) y perfil `admin` solo para crear y borrar"],
                ["Athena", "Motor versión 3 (por defecto) · tablas externas sobre S3"],
                ["jq", "1.6 o superior (lo instalaste en la Sala de máquinas)"],
                ["Región AWS", "us-east-1 (N. Virginia)"],
                ["Precio de lista Athena", "≈ 5 USD por TB escaneado, mínimo 10 MB por consulta (confírmalo en la página de precios)"],
            ],
        },
        "ticket": {
            "de": "Camila Torres · Analítica Comercial, Mercado Aurora",
            "texto": """Los dashboards de ventas no cuadran: el reporte de dirección dice una cosa y finanzas otra. Tengo los archivos del proveedor y una sospecha: **los datos mienten**.

No sé cómo ni cuánto. Necesito que **encuentres cada problema, me digas cuántas filas afecta y qué hacemos con cada caso**, y que dejes un proceso que **avise cuando algo vuelva a romperse**. Y que me demuestres que no se pierde ni se inventa ninguna fila.""",
        },
        "aprender": [
            "**Perfilar** datos desde la terminal ([[Pipe|pipes]], [[jq]]) y con SQL, antes de escribir una sola regla ([[Data profiling]])",
            "Validaciones como código: [[Exception handling|excepciones]] y [[Exit code|códigos de salida]]",
            "[[Quarantine|Cuarentena]] ([[Dead-letter queue]]) frente a fallar rápido, con un freno de seguridad",
            "[[Reconciliation|Reconciliar]] conteos y sumas entre capas, y detectar [[Schema drift|cambios de esquema]]",
            "Construir tu **Data Factory**: datos sintéticos con la respuesta correcta conocida",
        ],
        "practicar": [
            "Perfilar con la terminal y SQL **antes** de escribir una sola regla",
            "Escribir validaciones que dicen **qué falló y en cuántas filas**",
            "Reconciliar conteos y sumas entre capas, una y otra vez",
            "Decidir y **documentar** qué pasa con cada tipo de fila mala",
        ],
        "radar": ["Data quality", "Data profiling", "Dead-letter queue", "Quarantine", "Reconciliation", "Schema drift", "Deduplication", "Data contract", "Exception handling", "Exit code", "Pipe", "jq"],
        "arquitectura": {
            "title": "Arquitectura de la Misión 04",
            "nodes": [
                {"id": "fac", "label": "Data Factory", "sub": "semilla fija + defectos", "kind": "src", "col": 0, "row": 1},
                {"id": "man", "label": "MANIFEST.json", "sub": "la respuesta correcta", "kind": "store", "col": 0, "row": 2},
                {"id": "raw", "label": "S3 · raw/", "sub": "tal como llegó", "kind": "store", "col": 1, "row": 1},
                {"id": "iam", "label": "Rol IAM", "sub": "mínimo privilegio", "kind": "sec", "col": 1, "row": 2},
                {"id": "val", "label": "validate.py", "sub": "reglas + exit code", "kind": "proc", "col": 2, "row": 1},
                {"id": "rec", "label": "reconcile.py", "sub": "contra el manifiesto", "kind": "ops", "col": 2, "row": 2},
                {"id": "cur", "label": "S3 · curated/", "sub": "Parquet limpio", "kind": "store", "col": 3, "row": 0},
                {"id": "qua", "label": "S3 · quarantine/", "sub": "fila + motivo", "kind": "store", "col": 3, "row": 1},
                {"id": "ath", "label": "Athena", "sub": "perfilar y reconciliar", "kind": "proc", "col": 4, "row": 1},
            ],
            "edges": [["fac", "raw", "genera y sube"], ["fac", "man"], ["iam", "raw", "assume role"], ["raw", "val", "lee"], ["val", "cur", "filas buenas"], ["val", "qua", "filas malas"], ["man", "rec"], ["val", "rec", "report.json"], ["raw", "ath", "perfila"], ["cur", "ath"], ["qua", "ath", "reconcilia"]],
        },
        "datos": [
            {"nombre": "Datos sintéticos de ventas (los generas tú)", "url": "", "nota": "Pedidos (CSV, un archivo por semana), clientes (JSON paginado, como una API) y productos (Parquet), con **defectos inyectados** y un `MANIFEST.json` con la respuesta. No se descarga nada y **nada de esto se sube a GitHub**: la carpeta `data/` ya está en tu `.gitignore`."},
        ],
        "preguntate": [
            "¿Cómo sé que un número **está mal** si nadie me lo dice? ¿Contra qué lo comparo?",
            "Si una fila rompe una regla, ¿la **arreglo**, la **aparto** o **paro todo**? ¿Quién decide?",
            "¿Qué pasa si el proveedor **cambia el formato** o añade una columna mañana sin avisar?",
            "Si `raw = curated + cuarentena`, ¿puedo **estar seguro** de que no perdí ni inventé filas? ¿Qué podría esconder esa igualdad?",
            "¿Qué porcentaje de rechazo es **normal**? ¿A partir de cuál el problema ya no es de las filas sino del proveedor?",
            "Un importe negativo, ¿es un **error** o una devolución legítima? ¿Cómo lo averiguas?",
            "Mi validador dice que **todo está bien**. ¿Cómo desconfío de mi propio validador?",
            "¿Por qué probar mi pipeline con datos **inventados por mí** y con la respuesta anotada?",
        ],
        "misiones": [
            # ===================================================================== 0
            {"id": "arranque", "fase": "0 · Arranca y piensa primero", "titulo": "Arranque de sesión", "tiempo": "5 min", "bloques": [
                {"t": "txt", "md": "Abre **la terminal de tu computador** (en VS Code: *Terminal → New Terminal*), **no** *CloudShell*. Cada vez que te sientes a trabajar: inicia sesión en AWS y elige el perfil. Si ya hiciste la Sala de máquinas o la Misión 01, esto te sonará: es el mismo ritual."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Cada vez que te sientes a trabajar", "code": SH_ARRANQUE},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Solo la primera vez: las carpetas de esta misión", "code": SH_CARPETAS},
                {"t": "check", "md": "`get-caller-identity` imprime un JSON con tu `Account` (12 dígitos). Si dice *Token has expired*, repite el `aws sso login`."},
                {"t": "nota", "titulo": "Las siguientes sesiones", "md": "Entra a la misión con `cd ~/de-lab/misiones/p04`. Los comandos se escriben **desde esa carpeta**, salvo que el bloque diga otra cosa."},
            ]},
            {"id": "diseno", "fase": "0 · Arranca y piensa primero", "titulo": "Piensa antes de teclear: ¿cómo miente un archivo?", "tiempo": "15 min", "bloques": [
                {"t": "txt", "md": "Antes de generar nada, **escribe tus sospechas**. Un archivo de ventas puede mentir de muchas formas: valores que faltan, números que no cuadran, fechas raras, filas repetidas, columnas que cambian de sitio. Tu trabajo en esta misión es **encontrar, medir y decidir**, no adivinar."},
                {"t": "tarea", "md": "Crea `docs/diseno.md` (en `~/de-lab/misiones/p04/`, con VS Code) y responde:\n\n- **Seis formas** en que un archivo de ventas puede estar mal. Para cada una: ¿la **arreglarías**, la **apartarías** o **pararías todo**? ¿por qué?\n- Un **dibujo** del flujo: archivos que llegan → reglas → ¿adónde va lo bueno? ¿adónde va lo malo?\n- Una frase: ¿qué significa que el pipeline **«cuadra»**?"},
                {"t": "ask", "md": "¿Qué es peor para un reporte: **una fila que falta** o **una fila con un número falso pero creíble**? ¿Cuál es más fácil de detectar?"},
            ]},
            # ===================================================================== 1
            {"id": "cimientos", "fase": "1 · Cimientos seguros", "titulo": "Bucket, rol de mínimo privilegio y workgroup", "tiempo": "40 min", "bloques": [
                {"t": "txt", "md": "Si hiciste la Misión 01, esto ya lo conoces: aquí va **resumido**. Un [[S3|bucket]] para tus capas (`raw/`, `curated/`, `quarantine/`), un rol de [[Least privilege|mínimo privilegio]] para tus scripts y un workgroup de [[Athena]] con tope de escaneo. Tu bucket es **nuevo**: no reutilices el de otra misión."},
                {"t": "consola", "donde": "aws", "titulo": "Crear el bucket (S3 → Create bucket)", "pasos": [
                    "Entra por tu portal SSO a la consola de AWS. Arriba a la derecha elige **us-east-1**.",
                    "Busca **S3 → Create bucket**. Tipo: **General purpose**. Nombre: `delab-p04-<tus-iniciales>-<4 números>` (minúsculas, sin espacios). Anótalo: es tu `TU-BUCKET`.",
                    "**Object Ownership**: *ACLs disabled*. **Block Public Access**: deja las **4 casillas marcadas**. **Bucket Versioning**: *Disable*. **Default encryption**: *SSE-S3*.",
                    "**Tags**: `project=delab` y `pipeline=p04`. **Create bucket**.",
                ]},
                {"t": "consola", "donde": "aws", "titulo": "Política (IAM → Policies → Create policy)", "pasos": [
                    "Pestaña **JSON**, pega la política de abajo y **reemplaza `TU-BUCKET`** por tu bucket (cuatro veces).",
                    "**Next** → nombre `delab-p04-policy` → **Create policy**.",
                ]},
                {"t": "code", "lang": "json", "donde": "aws", "titulo": "delab-p04-policy (pégala en la pestaña JSON de la consola)", "code": POLICY},
                {"t": "nota", "titulo": "¿Por qué `s3:DeleteObject`?", "md": "Tu script de subida usará `aws s3 sync --delete`, que **borra** del destino lo que ya no existe en tu carpeta local. Es lo que hace la subida idempotente, pero por eso el permiso de borrar está limitado a **tres carpetas** del bucket (no a todo)."},
                {"t": "consola", "donde": "aws", "titulo": "Rol (IAM → Roles → Create role)", "pasos": [
                    "**Trusted entity type**: *AWS account* → *This account* → **Next**.",
                    "Marca `delab-p04-policy` → **Next**. Nombre del rol: `delab-p04-role` → **Create role**. Ábrelo y copia su **ARN**.",
                ]},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Abre tu archivo de configuración de AWS", "code": "code ~/.aws/config      # si el comando `code` no existe, abre el archivo desde VS Code: File → Open File…"},
                {"t": "code", "lang": "ini", "donde": "archivo", "titulo": "Añade esto AL FINAL de ~/.aws/config (con tu número de cuenta)", "code": INI_PERFIL},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Probar el rol (reemplaza TU-BUCKET)", "code": SH_PERFIL_TEST},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "El proyecto de la misión (reemplaza TU-BUCKET en el printf)", "code": SH_PROYECTO},
                {"t": "consola", "donde": "aws", "titulo": "Workgroup de Athena (Athena → Workgroups → Create workgroup)", "pasos": [
                    "Nombre `delab-p04`. Motor: **Athena SQL**.",
                    "**Query result configuration**: *Customer managed* y ubicación `s3://TU-BUCKET/athena-results/`. Deja **desmarcado** *Override client-side settings*.",
                    "**Create workgroup**. Ábrelo → **Execution controls → Edit** → *Data scanned limit* de **1 GB** por consulta.",
                    "Abre el **Query editor** y elige arriba a la derecha el workgroup `delab-p04`.",
                ]},
                {"t": "code", "lang": "sql", "donde": "athena", "titulo": "Primera consulta (pégala en el Query editor y pulsa Run)", "code": "SELECT current_date AS hoy, 1 + 1 AS dos;"},
                {"t": "check", "md": "`get-caller-identity --profile delab-p04` muestra `assumed-role/delab-p04-role/`; `aws s3 ls --profile delab-p04` da **AccessDenied**; el último comando de `uv` imprime tu bucket y `delab-p04`; y la consulta de Athena devuelve una fila."},
                {"t": "warn", "md": "Si `aws s3 ls s3://TU-BUCKET/` da AccessDenied, revisa que el nombre del bucket de la política **coincida letra por letra** en las cuatro apariciones. Si el rol no se puede asumir, mira su pestaña *Trust relationships*: debe confiar en tu cuenta."},
                {"t": "cost", "md": "Todo esto es gratis o centavos: el bucket cobra por GB-mes (unos pocos MB hoy) y Athena por datos escaneados (mínimo 10 MB por consulta ≈ 0,00005 USD). Presupuesto de la misión: **menos de 0,10 USD**."},
            ]},
            # ===================================================================== 2
            {"id": "factory", "fase": "2 · Tu Data Factory", "titulo": "Escribe tu Data Factory: datos sucios con la respuesta anotada", "tiempo": "80 min", "bloques": [
                {"t": "txt", "md": "Vas a construir una **Data Factory**: un programa que fabrica datos de ventas con **defectos sembrados a propósito** y anota la **respuesta correcta** en un manifiesto. Es un examen con hoja de respuestas: sabes cuántos errores sembraste, así que puedes comprobar si tu validador los encuentra **todos** y no inventa ninguno. La reutilizarás en la Misión 05 y en otras, por eso vive en `~/de-lab/factory/`."},
                {"t": "txt", "md": "**Determinista** quiere decir: con la misma *semilla* (*seed*, un número que fija la secuencia «al azar»), el programa genera **exactamente** los mismos datos. Sin eso no puedes repetir una prueba ni reproducir un error. La *huella* (*fingerprint*) es un resumen de todos los archivos: dos corridas con la misma huella produjeron datos idénticos."},
                {"t": "tabla", "cols": ["Pieza", "Contrato de la fábrica (no lo cambies: otras misiones lo usan)"], "filas": [
                    ["Archivo", "`~/de-lab/factory/delab_factory.py`. Solo necesita `pyarrow` (para el Parquet de productos)."],
                    ["Comando", "`uv run python ../../factory/delab_factory.py generate --out data/raw` (desde `~/de-lab/misiones/pNN`)"],
                    ["Parámetros", "`--seed 42` · `--orders 20000` · `--customers 2000` · `--products 150` · `--start 2024-01-01` · `--days 31` · `--defects all` (o `none`, o una lista) · `--rate 0.005`"],
                    ["Salida", "`orders/orders_part_01.csv`… (una por semana) · `customers/customers_page_001.json`… (500 por página, como una API) · `products/products.parquet` · `MANIFEST.json`"],
                    ["Desde Python", "`from delab_factory import generate` (con `~/de-lab/factory` en `sys.path`). Devuelve el manifiesto como un `dict`."],
                    ["Garantías", "Determinista (misma semilla y parámetros = misma huella) · **una fila, un defecto como máximo** · `MANIFEST.json` con la respuesta"],
                ]},
                {"t": "tabla", "cols": ["Tabla", "Columnas (todo el CSV es texto)"], "filas": [
                    ["Pedidos (CSV)", "`order_id, customer_id, product_id, order_ts, quantity, unit_price, amount, status`"],
                    ["Clientes (JSON)", "`{page, pages, page_size, total, data: [{customer_id, name, email, country, signup_date}]}`"],
                    ["Productos (Parquet)", "`product_id, name, category, list_price`"],
                ]},
                {"t": "tabla", "cols": ["Defecto (nombre fijo)", "Dónde", "Qué le pasa", "¿Se arregla?"], "filas": [
                    ["`dup_exact`", "pedidos", "Copia idéntica de otra fila, al final de su archivo", "Se descarta la copia"],
                    ["`dup_near`", "pedidos", "Mismo `order_id`, hora movida 1–5 minutos", "Se descarta la copia"],
                    ["`null_customer_id`", "pedidos", "`customer_id` vacío", "No: se aparta"],
                    ["`null_product_id`", "pedidos", "`product_id` vacío", "No: se aparta"],
                    ["`date_impossible`", "pedidos", "Fecha que no existe: 30 de febrero, mes 13, hora 25", "No: se aparta"],
                    ["`date_out_of_range`", "pedidos", "Fecha válida, pero meses antes o después de la ventana", "No: se aparta"],
                    ["`date_format_mixed`", "pedidos", "`DD/MM/AAAA HH:MM` en vez de ISO", "Sí: se normaliza"],
                    ["`amount_text`", "pedidos", "Importe como texto: `12.50 USD`, `N/A`, `$12.50`", "No: se aparta"],
                    ["`amount_negative`", "pedidos", "Importe negativo", "No: se aparta"],
                    ["`amount_mismatch`", "pedidos", "Importe distinto de cantidad × precio unitario", "No: se aparta"],
                    ["`status_dirty`", "pedidos", "Estado con mayúsculas o espacios", "Sí: se normaliza"],
                    ["`orphan_customer`", "pedidos", "`customer_id` que no existe en clientes", "No: se aparta"],
                    ["`orphan_product`", "pedidos", "`product_id` que no existe en productos", "No: se aparta"],
                    ["`schema_drift`", "último archivo", "Trae una columna `channel` en medio y llama `total_amount` al importe", "Sí: se mapea (el proveedor lo confirmó)"],
                    ["`cust_dup_id`", "clientes", "Cliente repetido", "Solo se cuenta"],
                    ["`cust_null_email`", "clientes", "`email` nulo", "Solo se cuenta"],
                    ["`prod_category_dirty`", "productos", "Categoría con mayúsculas o espacios", "Solo se cuenta"],
                    ["`prod_bad_price`", "productos", "Precio 0 o negativo", "Solo se cuenta"],
                ]},
                {"t": "nota", "titulo": "Las reglas del juego", "md": "**Una fila, un defecto.** Una clase `Picker` reparte posiciones **distintas**, así las cuentas del manifiesto son exactas. **Cuántas filas por defecto:** `max(1, round(rate × filas))`. **Dinero:** siempre en centavos enteros y `Decimal` al leer; con `float` aparecen errores como `0.1 + 0.2 = 0.30000000000000004`."},
                {"t": "tarea", "md": "Guarda el esqueleto como `~/de-lab/factory/delab_factory.py` (con VS Code) y **completa los 8 TODO**. Hazlo por orden: primero 1 y 2 (la base), luego 3–6 (los defectos de fechas e importes), 7 (los duplicados) y 8 (la respuesta del manifiesto). Todo lo demás ya viene hecho: **léelo**, es parte de lo que aprendes.", "lang": "python", "donde": "archivo", "titulo": "delab_factory.py (esqueleto)", "code": FACTORY_SKEL},
                {"t": "hint", "niveles": list(H_RNG)},
                {"t": "hint", "niveles": list(H_PICKER)},
                {"t": "hint", "niveles": list(H_DATES)},
                {"t": "hint", "niveles": list(H_AMOUNTS)},
                {"t": "hint", "niveles": list(H_COPIES)},
                {"t": "hint", "niveles": list(H_EXPECTED)},
                {"t": "ask", "md": "Si usaras `random.random()` sin semilla, ¿qué dejarías de poder hacer? Y si dos defectos cayeran en **la misma fila**, ¿qué cuenta del manifiesto se rompería?"},
            ]},
            {"id": "factory-run", "fase": "2 · Tu Data Factory", "titulo": "Córrela dos veces: ¿misma huella?", "tiempo": "20 min", "bloques": [
                {"t": "txt", "md": "`uv run python …` ejecuta tu programa con el Python y las librerías **de esta misión**. Corre la fábrica **dos veces con la misma semilla** (en carpetas distintas) y una vez con **otra** semilla. Compara la línea `fingerprint`."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Cuatro corridas (desde misiones/p04)", "code": SH_FACTORY_RUN},
                {"t": "check", "md": "Las corridas con **semilla 42** imprimen la **misma** huella (`data/raw` y `data/raw2`); la de **semilla 43** imprime otra. `data/raw/orders` tiene 5 archivos (31 días ÷ 7 = 5 semanas, la última incompleta). Con `--defects none` se genera lo mismo, **limpio**."},
                {"t": "warn", "md": "**Si algo falla:**\n\n- `NotImplementedError`: te falta un TODO (el mensaje dice cuál, mira la línea).\n- `ModuleNotFoundError: pyarrow`: estás en otra carpeta; corre `uv add pyarrow` dentro de `misiones/p04`.\n- Dos corridas con la misma semilla dan **huellas distintas**: algo usa el azar global (`random.random()`), el reloj o el orden de un `set`. La fábrica entera debe salir de `Random(seed)`.\n- `No hay filas suficientes…`: bajaste `--orders` o subiste `--rate`."},
                {"t": "nota", "titulo": "No abras todavía MANIFEST.json", "md": "`data/raw/MANIFEST.json` es **la hoja de respuestas**. Ya sabes **qué tipos** de defecto sembraste, pero no **cuántos** ni **dónde**: eso lo vas a descubrir **midiendo** (siguiente paso) y solo después lo compararás con el manifiesto."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Guarda tu fábrica en Git (es código, no datos)", "code": SH_FACTORY_COMMIT},
                {"t": "ask", "md": "Pasaste de «el azar» a «el azar **reproducible**». ¿Qué ganaste para **depurar**? ¿Y para que otra persona (tu evaluador) pueda comprobar tu trabajo?"},
            ]},
            # ===================================================================== 3
            {"id": "perfila-terminal", "fase": "3 · Perfila antes de opinar", "titulo": "Perfila con la terminal: wc, cut, sort, uniq y jq", "tiempo": "35 min", "bloques": [
                {"t": "txt", "md": "[[Data profiling|Perfilar]] es **mirar los datos con números** antes de escribir reglas: cuántas filas, qué valores se repiten, qué no tiene la forma esperada. Un [[Pipe|pipe]] (`|`) pasa la salida de un comando como entrada del siguiente, como una cadena de montaje. Todo esto funciona en Git Bash y en macOS."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Primero: los archivos", "code": SH_PERFIL_ARCHIVOS},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Después: columna por columna (en la primera semana)", "code": SH_PERFIL_COLUMNAS},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Los clientes son JSON: ahí manda jq", "code": SH_PERFIL_JQ},
                {"t": "tarea", "md": "Crea `docs/hallazgos.md` con una fila por cada cosa rara que encuentres, **sin mirar el manifiesto**:\n\n| Hallazgo | Cómo lo encontré (comando) | Filas afectadas (≈) | ¿Qué haría con esas filas? |\n|---|---|---|---|\n\nPor ejemplo: «un archivo tiene un encabezado distinto». Apunta también lo que **no** pudiste medir con la terminal."},
                {"t": "check", "md": "Sin abrir el manifiesto debes poder decir: **qué archivo** tiene el encabezado distinto, cuántos `order_id` se repiten, cuántas filas de la parte 1 no tienen cliente, cuántos valores distintos de `status` hay y cuáles sobran, y cuántos clientes no tienen email."},
                {"t": "warn", "md": "Una fecha como `2024-02-30` **sí tiene forma ISO** (`AAAA-MM-DDTHH:MM:SS`): la expresión regular no la atrapa. **La forma no basta**: hay que *intentar leerla*. Eso lo hará SQL en el próximo paso. Y con los comandos de arriba, el encabezado de cada archivo también cuenta como una línea."},
                {"t": "ask", "md": "`wc -l` te dio las líneas de cada archivo. ¿Cuál archivo es el «raro» y **cómo lo supiste** sin abrirlo? ¿Qué le pasaría a un programa que lea columnas **por posición**?"},
            ]},
            {"id": "perfila-sql", "fase": "3 · Perfila antes de opinar", "titulo": "Perfila con SQL en Athena", "tiempo": "35 min", "bloques": [
                {"t": "txt", "md": "Sube tus datos a S3 (capa **raw**: tal cual, sin tocar) y regístralos en Athena como tablas **externas**: el dato no se mueve, el catálogo solo apunta. Los pedidos se leen **todos como texto**: así un dato sucio no rompe la carga y tú decides qué hacer con él ([[Data quality|calidad]] como código, no como sorpresa)."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Sube la capa raw (el manifiesto se queda en tu computador)", "code": SH_SUBIR_RAW},
                {"t": "code", "lang": "sql", "donde": "athena", "titulo": "01_raw_tables.sql (reemplaza TU-BUCKET; ejecuta UNA sentencia a la vez)", "code": SQL_RAW},
                {"t": "check", "md": "`SELECT count(*) FROM delab_p04.raw_orders` devuelve la **suma de `wc -l` de los cinco archivos menos 5** (un encabezado por archivo). Si no coincide, algún archivo no se subió."},
                {"t": "tarea", "md": "Guarda esto como `sql/perfil.sql`, completa los huecos `___` y ejecuta **una consulta a la vez** en Athena. Anota en `docs/hallazgos.md` **lo que SQL te mostró y la terminal no**.", "lang": "sql", "donde": "athena", "titulo": "sql/perfil.sql", "code": SQL_PROFILE_SKEL},
                {"t": "hint", "niveles": list(H_SQL)},
                {"t": "check", "md": "Con SQL ya puedes decir: **en qué archivo** se descuadran las columnas (P4), cuántas fechas **no existen** de verdad (P5), cuántas caen **fuera del mes** (P6) y cuántos productos **no están en el catálogo** (P8). El último archivo se ve muy raro en `quantity`: ¿por qué?"},
                {"t": "cost", "md": "Cada consulta escanea unos pocos MB y se cobra el **mínimo de 10 MB ≈ 0,00005 USD**. Aun así, el tope de 1 GB de tu workgroup protege tus futuras consultas."},
                {"t": "ask", "md": "Athena leyó el último archivo **sin quejarse**, pero con los valores corridos de columna. ¿Qué habría pasado si hubieras cargado esa tabla a un reporte sin perfilar? ¿Cómo lo habrías notado?"},
            ]},
            # ===================================================================== 4
            {"id": "validar", "fase": "4 · Validar y apartar", "titulo": "Escribe validate.py: reglas como código", "tiempo": "70 min", "bloques": [
                {"t": "txt", "md": "Una regla de calidad es **una función que dice «sí» o lanza una excepción** con el motivo. Una [[Exception handling|excepción]] interrumpe lo que se hacía y viaja hasta quien sepa manejarla (un `try/except`). El [[Exit code|código de salida]] es el número con el que termina el programa: **0 = todo bien**, otro número = algo falló. Así un orquestador entiende tu programa sin leer sus mensajes."},
                {"t": "tabla", "cols": ["Código", "Significa", "Cuándo"], "filas": [
                    ["`0`", "Todo bien", "No hubo filas malas, o el rechazo quedó dentro del umbral (`--max-bad-pct`)"],
                    ["`1`", "Se violaron reglas", "Modo `fail` con filas malas, o el **freno** se activó (demasiado rechazo)"],
                    ["`2`", "Error de uso o de esquema", "Faltan columnas, no hay archivos o una fecha está mal escrita"],
                ]},
                {"t": "tarea", "md": "Guarda el esqueleto como `validate.py` (en `~/de-lab/misiones/p04/`, con VS Code) y **completa los 7 TODO**. Los motivos tienen **nombres fijos** (los mismos del manifiesto de tu fábrica). Lo demás —leer los archivos, tolerar el esquema distinto, escribir Parquet y cuarentena, el reporte— ya viene hecho: léelo.", "lang": "python", "donde": "archivo", "titulo": "validate.py (esqueleto)", "code": VALIDATE_SKEL},
                {"t": "hint", "niveles": list(H_R_VACIOS)},
                {"t": "hint", "niveles": list(H_R_FECHA)},
                {"t": "hint", "niveles": list(H_R_IMPORTE)},
                {"t": "hint", "niveles": list(H_R_DUP)},
                {"t": "hint", "niveles": list(H_R_MODOS)},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Primero con datos LIMPIOS, después con los sucios", "code": SH_VALIDAR},
                {"t": "check", "md": "Con `data/clean`: **0 filas malas** y código `0` (si no, tu validador inventa problemas: un falso positivo). Con `data/raw`: una lista de motivos con sus conteos, un **AVISO de esquema** en `orders_part_05.csv` y código `0` (con los valores por defecto el rechazo es de ≈ 5 %, por debajo del 10 % de umbral)."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "El freno de seguridad: baja el umbral", "code": SH_FRENO},
                {"t": "check", "md": "Con `--max-bad-pct 3` el código de salida es **1**, aparece un mensaje en rojo y `data/out_freno` **no tiene** carpeta `curated`. Quitar el freno ahora «para que pase» sería esconder el problema."},
                {"t": "warn", "md": "Si ves `NotImplementedError`, te falta un TODO. Si ves `SchemaError: faltan clientes o productos`, estás apuntando a una carpeta sin `customers/` o `products/`. Si el conteo de un motivo no te cuadra, **no toques el manifiesto**: revisa el **orden** de tus reglas (¿evalúas «importe negativo» antes que «importe distinto de cantidad × precio»?)."},
                {"t": "ask", "md": "`dup_near`: dos filas con el mismo `order_id` y distinta hora. Tu validador **conserva la primera** y aparta la segunda. ¿Es la correcta? ¿Y si los archivos llegaran en **otro orden**? ¿Qué le preguntarías al proveedor?"},
            ]},
            {"id": "cuarentena", "fase": "4 · Validar y apartar", "titulo": "Cuarentena: lo malo no se pierde, se guarda con su motivo", "tiempo": "30 min", "bloques": [
                {"t": "txt", "md": "En sistemas de mensajes, una [[Dead-letter queue]] es el buzón donde caen los mensajes que no se pudieron procesar. Tu carpeta `quarantine/` cumple el mismo papel con [[Quarantine|cuarentena]]: la fila mala **no desaparece ni se esconde**; queda guardada con su **motivo**, su **archivo de origen**, su **número de línea** y su **línea original**, para revisarla o reprocesarla."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Mira lo que escribió tu validador (con jq y pipes)", "code": SH_CUARENTENA},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Sube las dos capas a S3 (idempotente)", "code": SH_SUBIR_CAPAS},
                {"t": "code", "lang": "sql", "donde": "athena", "titulo": "03_curated_quarantine.sql (reemplaza TU-BUCKET)", "code": SQL_CURATED},
                {"t": "check", "md": "Las dos tablas devuelven filas. En `quarantine_orders` ves `reason`, `source_file`, `line_no` y `raw_line`: con eso **cualquiera** puede abrir el archivo original y ver la fila exacta. En `curated_orders`, `dq_reason` está vacío (solo se usa en el modo `flag`)."},
                {"t": "warn", "md": "Si Athena dice `HIVE_BAD_DATA` o un tipo incompatible en `curated_orders`, el tipo de la tabla no coincide con el del Parquet. Mira el esquema real del archivo (en **tu terminal**) y ajusta la tabla:\n\n```bash local\nuv run python -c \"import pyarrow.parquet as pq; print(pq.read_schema('data/out/curated/orders.parquet'))\"\n```"},
                {"t": "tarea", "md": "Crea `docs/reglas.md`: una fila por defecto, con la **regla**, tu **decisión** (arreglar, apartar o parar todo) y el **porqué de negocio**. Es tu [[Data contract|contrato de datos]] en miniatura: lo que le prometes (y le exiges) al proveedor.\n\n| Defecto | Regla | Decisión | ¿Por qué? |\n|---|---|---|---|"},
                {"t": "ask", "md": "Un importe **negativo**: ¿es un error o una devolución legítima? ¿Quién lo decide: tú, el negocio o los datos? ¿Qué le preguntarías a Camila?"},
            ]},
            # ===================================================================== 5
            {"id": "reconciliar", "fase": "5 · Reconcilia y decide", "titulo": "Reconcilia: ¿cuadra todo?", "tiempo": "30 min", "bloques": [
                {"t": "txt", "md": "[[Reconciliation|Reconciliar]] es contar lo mismo **por dos caminos** y exigir que den igual. Aquí hay tres: lo que dice tu **validador** (`report.json`), lo que dice **Athena** sobre S3 y lo que dice el **manifiesto** de tu fábrica. La regla de oro: `raw = curated + cuarentena`. Ninguna fila se pierde ni se inventa."},
                {"t": "code", "lang": "python", "donde": "archivo", "titulo": "reconcile.py (cópialo tal cual en misiones/p04/)", "code": RECONCILE},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Compara el reporte con el manifiesto", "code": SH_RECONCILE},
                {"t": "check", "md": "Todas las líneas dicen `OK`, termina con «N de N comprobaciones coinciden» y el código de salida es `0`. Si alguna dice `DIF`, **no la ignores**: la línea te dice qué esperaba el manifiesto y qué encontró tu validador."},
                {"t": "warn", "md": "**Si ves `DIF`:** (1) en filas `raw`: regeneraste los datos con otra semilla después de validar; (2) en un motivo: el nombre del motivo no es el del manifiesto o dos de tus reglas se pisan (el **orden**); (3) en el importe: normalizaste algo que no debías o dejaste pasar una fila mala; (4) en clientes o productos: revisa `check_dims`."},
                {"t": "tarea", "md": "Ahora reconcilia **en Athena**, que ve lo que realmente quedó en S3. Guarda esto como `sql/reconciliar.sql`, completa los huecos y ejecuta una consulta a la vez.", "lang": "sql", "donde": "athena", "titulo": "sql/reconciliar.sql", "code": SQL_RECON_SKEL},
                {"t": "hint", "niveles": list(H_RECON)},
                {"t": "check", "md": "En Athena: `raw` = `curated` + `cuarentena`; los motivos y sus conteos **coinciden** con `report.json` y con el manifiesto; `repetidos` en curated es **0**; el importe de curated coincide con `curated_amount_sum`."},
                {"t": "tarea", "md": "Crea `docs/reconciliacion.md` con una tabla de tres columnas —**manifiesto**, **report.json**, **Athena**— para: filas raw, filas curated, filas en cuarentena, importe de curated y conteo por motivo. Si hay una diferencia, explica **por qué**."},
                {"t": "ask", "md": "Si `raw = curated + cuarentena` se cumple, ¿puedes estar **seguro** de que no se perdió ni se inventó nada? ¿Qué error **no** detecta esa igualdad? (Pista: ¿y si una regla aparta una fila **buena**?)"},
            ]},
            {"id": "decidir", "fase": "5 · Reconcilia y decide", "titulo": "Decide con números: fallar, apartar o marcar", "tiempo": "40 min", "bloques": [
                {"t": "txt", "md": "Tu validador sabe hacer tres cosas ante una fila mala: **parar todo** (*fail fast*), **apartarla y seguir** (cuarentena, con freno) o **marcarla y dejarla pasar**. Las tres son válidas. Cuál elegir depende de **quién consume** los datos y **qué cuesta equivocarse**. Corre las tres con los mismos datos y compara."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Los tres modos con los mismos datos", "code": SH_MODOS},
                {"t": "tarea", "md": "Rellena la **ficha de trade-offs** (más abajo, en *Punto de decisión*) con **tus números**: filas en cada capa, importe total de curated en cada modo (¿cuánto cambia?), códigos de salida y qué vería un dashboard que consulte curated sin saber en qué modo corrió."},
                {"t": "warn", "md": "En modo `flag` la capa curated **incluye** las filas malas (con `dq_reason`): quien sume `amount` sin filtrar ese campo sumará negativos y textos como cero. Eso **es** la desventaja de marcar: la calidad pasa a ser problema del consumidor."},
                {"t": "tarea", "md": "Escribe `docs/adr-001-fila-mala.md` con la plantilla (usa **tus números** para justificar). Después deja el repositorio listo para otra persona:\n\n- `README.md` de la misión: qué hace, cómo correrlo (comandos exactos), arquitectura y resultados de la reconciliación.\n- Un historial de commits con **mensajes que expliquen el porqué** (al menos 6).", "lang": "markdown", "donde": "archivo", "titulo": "Plantilla ADR", "code": ADR},
                {"t": "check", "md": "`git log --oneline` cuenta la historia de tu misión y el README permite a otra persona regenerar los datos, validar y reconciliar **sin preguntarte nada**."},
                {"t": "ask", "md": "Si el rechazo subiera de 5 % a 30 % de un día para otro, ¿qué te dice el **freno**? ¿Es un problema de las filas o del proveedor? ¿A quién avisas, y con qué información?"},
            ]},
            # ===================================================================== 6
            {"id": "caos", "fase": "6 · Caos controlado", "titulo": "Caos: algo cambió y nadie te dijo qué", "tiempo": "30 min", "bloques": [
                {"t": "txt", "md": "Tu evaluador te entregará un archivo `.zip` (por chat o correo, **no por GitHub**) con los pedidos de **febrero**, cambiados de una forma que **no te cuenta**. Tu pipeline debe correr sobre él. Lo que importa: **detectar** que algo cambió, **explicarlo** con números y **añadir una regla** que lo atrape la próxima vez."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Prepara la carpeta (descomprime el zip DENTRO de data/chaos con tu explorador de archivos)", "code": SH_CAOS_PREP},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Corre tu validador sobre febrero", "code": SH_CAOS_RUN},
                {"t": "tarea", "md": "Crea `docs/caos.md` y responde con evidencia (comandos, conteos):\n\n1. ¿Tu validador dio código `0` o `1`? ¿Eso significa que los datos están bien?\n2. **Qué cambió** respecto al mes anterior y **cómo lo descubriste** (perfila por archivo: filas, promedio de importe, máximos, duplicados).\n3. La **regla nueva** que lo detecta, escrita en `validate.py`, y una **prueba**: ¿la regla atrapa el caos **y** deja pasar enero limpio?\n4. ¿Qué pondrías en el **contrato** con el proveedor para que no vuelva a pasar?"},
                {"t": "hint", "niveles": list(H_CAOS)},
                {"t": "check", "md": "Tienes un párrafo que explica **qué cambió**, con dos números que lo prueban; una regla nueva que lo atrapa; y la reconciliación de enero **sigue cuadrando** (la regla nueva no aparta filas buenas de enero)."},
                {"t": "nota", "titulo": "Si tu evaluador aún no te envió el archivo", "md": "Haz el ensayo con alguien más: pídele a otra persona (o a tu tutora de IA, **sin que te cuente qué cambió**) que modifique en secreto una de las cinco partes de `data/chaos/orders/` y trabaja desde cero. La condición es no ver el cambio: si lo ves, ya no es caos, es un ejercicio."},
                {"t": "warn", "md": "Cuidado al escribir una regla nueva: el **catálogo también tiene filas malas** (por ejemplo, productos con precio 0). Una regla que compare con el catálogo debe **ignorar esos productos**, o apartarás pedidos de enero que eran buenos."},
                {"t": "ask", "md": "Tu validador pasó **todas** las reglas y los datos estaban mal. ¿Qué te enseña eso sobre las reglas **por fila**? ¿Qué tipo de comprobación necesita mirar **el conjunto**?"},
            ]},
        ],
        "decision": {
            "titulo": "¿Qué haces con una fila mala?",
            "contexto": "Las tres opciones **funcionan**. La pregunta es cuál elegirías **para quién, con qué costo de equivocarte y con qué rastro**. Responde con tus mediciones, no con opiniones.",
            "opciones": [
                {"id": "A", "nombre": "Fallar todo el lote (fail fast)", "desc": "Si **una sola fila** rompe una regla, el pipeline se detiene, no publica nada y sale con código distinto de 0.", "pros": "Nadie consume datos dudosos; el problema se ve **de inmediato**; muy simple de razonar.", "contras": "Una fila mala bloquea **todo**; cada incidente exige a una persona; poco práctico con proveedores imperfectos."},
                {"id": "B", "nombre": "Apartar a cuarentena y seguir (con freno)", "desc": "Las filas malas van a `quarantine/` con su motivo y las buenas siguen. Si se aparta más de un umbral, el **freno** detiene la publicación.", "pros": "Lo bueno llega a tiempo; lo malo queda **guardado y auditable**; se puede **reprocesar** al arreglar una regla.", "contras": "Hay que **mirar** la cuarentena (si nadie la mira, es un cementerio); el umbral del freno es una decisión de negocio; más piezas que mantener."},
                {"id": "C", "nombre": "Marcar y dejar pasar", "desc": "Todas las filas llegan a curated, con una bandera (`dq_reason`) que dice si tienen un problema.", "pros": "**Cero pérdida** de filas; útil cuando auditoría exige verlo todo; el consumidor decide.", "contras": "Quien no filtra la bandera suma datos malos; la calidad pasa al consumidor; con errores de tipo la fila tiene **nulos** por todas partes."},
            ],
            "instruccion": "Corre los tres modos con los mismos datos, y también uno con `--max-bad-pct 3`. Anota lo que dice cada `report.json` y escribe tu ADR con esos números.",
            "filas": [
                "Filas que llegan a **curated** (modos fail / quarantine / flag)",
                "Filas en **cuarentena** y % de rechazo",
                "**Importe total** de curated en cada modo (¿cuánto cambia?)",
                "Código de salida con tus datos y con `--max-bad-pct 3`",
                "Qué ve **un dashboard** que consulte curated sin saber el modo",
                "**Riesgo** de cada modo: qué se pierde o se esconde",
                "Cuánto cuesta **reprocesar** después de arreglar una regla",
                "Quién se entera, y **cuándo**, de que algo falló",
                "Tu veredicto en una frase (y cuándo cambiarías de opinión)",
            ],
        },
        "cierre": {
            "entrega": [
                "**Data Factory v1** en `~/de-lab/factory/`: determinista (misma semilla = misma huella), con defectos controlados y un `MANIFEST.json` con la respuesta. Lista para reutilizarse en otras misiones.",
                "**Mínimo privilegio:** bucket nuevo con acceso público bloqueado, política y rol sin comodines, y perfil de la CLI sin llaves.",
                "**Perfilado** documentado (`docs/hallazgos.md`) con terminal y con SQL, hecho **antes** de las reglas.",
                "**Validador** (`validate.py`) con reglas como código, excepciones, tres modos, freno de seguridad y códigos de salida.",
                "**Cuarentena** en S3 con motivo, archivo y línea de origen, consultable desde Athena.",
                "**Reconciliación** de tres vías (manifiesto, reporte, Athena): `raw = curated + cuarentena`.",
                "**Ficha de trade-offs + ADR** sobre qué hacer con una fila mala, con tus números.",
                "**Caos** resuelto: qué cambió, cómo lo detectaste y la regla nueva con su prueba.",
                "**README + historial de commits** con mensajes útiles; **teardown** verificado.",
            ],
            "teardown": [
                {"t": "Guarda tus evidencias **en el repositorio**: `docs/` (hallazgos, reglas, reconciliación, ADR, caos), el README y la salida de `reconcile.py`. Después de borrar no podrás recuperar nada de S3."},
                {"t": "Athena: elimina tablas y base de datos (las tablas externas no borran los datos de S3; eso lo hace el paso siguiente).", "lang": "sql", "donde": "athena", "titulo": "Athena", "code": "DROP TABLE IF EXISTS delab_p04.raw_orders;\nDROP TABLE IF EXISTS delab_p04.raw_products;\nDROP TABLE IF EXISTS delab_p04.curated_orders;\nDROP TABLE IF EXISTS delab_p04.quarantine_orders;\nDROP DATABASE IF EXISTS delab_p04;"},
                {"t": "S3: vacía y elimina el bucket completo (usa tu perfil `admin`).", "lang": "bash", "donde": "local", "titulo": "S3", "code": "cd ~/de-lab/misiones/p04\nset -a; source .env; set +a     # recarga DELAB_BUCKET (por si abriste una terminal nueva)\naws s3 rm s3://$DELAB_BUCKET --recursive --dryrun --profile admin    # mira qué borraría\naws s3 rb s3://$DELAB_BUCKET --force --profile admin"},
                {"t": "**Consola de AWS** → Athena → Workgroups: selecciona `delab-p04` y pulsa **Delete**."},
                {"t": "**Consola de AWS** → Glue → Databases: comprueba que la base `delab_p04` **ya no existe**."},
                {"t": "**Consola de AWS** → IAM (higiene, no cuesta): elimina el rol `delab-p04-role` y la política `delab-p04-policy`. Después quita el bloque `[profile delab-p04]` de `~/.aws/config`."},
                {"t": "Local: borra los datos de la misión. **NO borres `~/de-lab/factory/`**: la reutilizarás en la Misión 05 y en otras.", "lang": "bash", "donde": "local", "titulo": "Local", "code": "rm -rf ~/de-lab/misiones/p04/data\nls ~/de-lab/factory          # debe seguir ahí: delab_factory.py"},
                {"t": "**Mañana**, revisa *Billing → Bills* o *Cost Explorer* (consola de AWS): no debe aparecer ningún cargo nuevo de S3 ni de Athena. Anota el costo total de la misión en tu README."},
            ],
            "retro": [
                "¿Qué defecto fue el más difícil de **encontrar** y cuál el más difícil de **decidir**? ¿Por qué no son el mismo?",
                "¿Qué te sorprendió en los números (porcentaje de rechazo, importe que cambia entre modos, el caos)?",
                "¿Qué concepto sientes que aún no podrías explicar sin mirar tus notas?",
            ],
            "pitch": {
                "guia": "En 30 segundos explica **cómo sabes que tu pipeline no pierde ni inventa filas**.",
                "ejemplo": "Cuento por tres caminos: mi validador, Athena sobre S3 y el manifiesto de mi fábrica, que sé que es correcto porque yo sembré los errores. Cada fila de raw acaba en curated o en cuarentena con su motivo, y las tres cuentas coinciden. Y si el rechazo pasa del umbral, el programa sale con código 1 y no publica nada...",
            },
            "practica": [
                {"en": "How do you decide whether a bad row should fail the pipeline, go to quarantine, or just be flagged?", "es": "¿Cómo decides si una fila mala debe detener el pipeline, ir a cuarentena o solo marcarse?"},
                {"en": "What does it mean to reconcile two layers of a pipeline, and what can a matching row count still hide?", "es": "¿Qué significa reconciliar dos capas de un pipeline y qué puede esconder aún un conteo de filas que coincide?"},
                {"en": "How would you detect schema drift in a CSV feed before it corrupts a table?", "es": "¿Cómo detectarías un cambio de esquema en un feed CSV antes de que dañe una tabla?"},
                {"en": "Why generate synthetic data with a known answer key to test a data-quality pipeline?", "es": "¿Por qué generar datos sintéticos con una respuesta conocida para probar un pipeline de calidad de datos?"},
                {"en": "What is a dead-letter queue, and what information should each quarantined record carry?", "es": "¿Qué es una dead-letter queue y qué información debería llevar cada registro en cuarentena?"},
            ],
            "reunion": """En el **oral de cierre (20 min)** vas a:

1. **Mostrar** (3 min): tu fábrica corriendo dos veces con la misma huella, `reconcile.py` con todo en `OK` y el bucket vacío después del teardown.
2. **Responder** (≈ 12 min): preguntas abiertas sobre tus reglas, tu decisión (fallar, apartar o marcar), tu reconciliación y el caos.
3. **Transferir** (≈ 5 min): tu evaluador cambiará una condición (un proveedor nuevo, un umbral, un requisito de auditoría) y te pedirá que rediseñes en voz alta.

**Trae abiertos:** tu ficha de trade-offs, tu ADR, `docs/reglas.md` y `docs/caos.md`. **No traigas** respuestas memorizadas: trae tus números.""",
        },
    },

    # =========================================================================================
    "evaluador": {
        "resumen": """Misión de **calidad de datos**: el estudiante construye una Data Factory con la respuesta conocida (la reutilizará en la M05), perfila **antes** de opinar, escribe un validador con excepciones y códigos de salida, aparta lo malo con motivo y **reconcilia por tres caminos**. **Prioriza:** perfilado previo, reconciliación honesta, decisión medida (fallar / apartar / marcar) y la reacción ante el caos.

No exijas reglas perfectas: exige que sepa **por qué** cada fila se arregla, se aparta o detiene todo, y que desconfíe de su propio validador. Antes de la reunión revisa: repositorio, `docs/`, ADR y evidencias de teardown (≈ 20 min). Su ficha la verás en su pantalla.

**Esta guía se redactó sin ejecutar nada** (ni el código, ni el SQL, ni los comandos). Antes de la primera reunión **corre tú** la fábrica y el validador de `referencia` con los valores por defecto y confirma las cifras de la clave.

**El caos:** tú preparas el archivo (receta en la clave) y se lo entregas por un canal que no sea GitHub, **sin decirle qué cambiaste**. Elige una sola mutación por estudiante.""",
        "conceptos_nucleo": [
            {"k": "Data quality", "nombre": "Calidad de datos como código", "insignia": "✅ Calidad como código"},
            {"k": "Quarantine", "nombre": "Cuarentena con motivo y rastro", "insignia": "🧪 Cuarentena"},
            {"k": "Reconciliation", "nombre": "Reconciliación entre capas", "insignia": "⚖️ Cuadra"},
            {"k": "Schema drift", "nombre": "Cambio de esquema detectado", "insignia": "🧬 Esquema vigilado"},
            {"k": "Exit code", "nombre": "Fallar con sentido: códigos de salida y freno", "insignia": "🚦 Falla con sentido"},
        ],
        "checklist": [
            {"id": "c1", "item": "Cimientos seguros: bucket nuevo, política y rol de **mínimo privilegio**", "verificar": "Consola de S3 (acceso público bloqueado, cifrado). Política: tres prefijos concretos, sin `s3:*`. Pide `aws s3 ls --profile delab-p04` (debe fallar).", "rojas": "`s3:*`, `Resource: *`; reutiliza el bucket de otra misión; usa el perfil admin para los scripts.", "pts": 3},
            {"id": "c2", "item": "**Data Factory determinista** y reutilizable", "verificar": "Ejecuta la fábrica **dos veces en vivo**: misma huella. Con otra semilla: huella distinta. `--defects none` produce datos limpios. Revisa que cada tabla tenga su propio `Random` y que el dinero sea entero/`Decimal`, nunca `float`.", "rojas": "Usa `random.random()` global, el reloj o un `set` sin ordenar; las corridas difieren; usa `float` para dinero.", "pts": 7},
            {"id": "c3", "item": "Defectos inyectados y **manifiesto** correcto", "verificar": "Abre su `MANIFEST.json`: cada defecto con conteo e ids; «una fila, un defecto» (los ids no se repiten entre defectos); `expected` coherente (raw = curated + cuarentena).", "rojas": "Defectos que se pisan; manifiesto sin ids; `expected` que no suma.", "pts": 6},
            {"id": "c4", "item": "**Perfilado** antes de las reglas (terminal y SQL)", "verificar": "`docs/hallazgos.md` con comandos y cifras **previas** a su validador (git log lo prueba). Debe mencionar el archivo con esquema distinto y lo que SQL vio y la terminal no (fechas que no existen, huérfanos).", "rojas": "Hallazgos copiados del manifiesto; sin comandos; solo lista, sin cifras.", "pts": 5},
            {"id": "c5", "item": "**Validador**: reglas como código, excepciones y códigos de salida", "verificar": "Ejecuta `validate.py` en los tres modos y con `--max-bad-pct 3`: códigos 0/1 correctos; datos limpios = 0 falsos positivos; el orden de reglas da un único motivo por fila.", "rojas": "`except: pass`; imprime pero siempre sale con 0; reglas que dependen del orden sin saberlo; `float` con dinero.", "pts": 8},
            {"id": "c6", "item": "**Cuarentena** con motivo, origen y línea, consultable", "verificar": "En Athena: `SELECT reason, source_file, line_no, raw_line FROM quarantine_orders LIMIT 5`. Debe poder reprocesar una fila a partir de `raw_line`.", "rojas": "Cuarentena sin motivo; sin la línea original; sobrescrita en cada corrida sin id de corrida.", "pts": 5},
            {"id": "c7", "item": "**Reconciliación** de tres vías cuadra", "verificar": "`reconcile.py` con todo `OK`; Athena: raw = curated + cuarentena, `repetidos = 0`, importe igual al del manifiesto. Pídele explicar un `DIF` que haya tenido.", "rojas": "Reconcilia solo contra su propio reporte; «cuadra» sin evidencia; ajusta el manifiesto para que coincida.", "pts": 6},
            {"id": "c8", "item": "**Decisión medida** (fallar / apartar / marcar) + ADR", "verificar": "La ficha tiene números de sus tres corridas (filas por capa, importe en cada modo, códigos de salida). El ADR nombra opciones descartadas y cuándo cambiaría de opinión.", "rojas": "Celdas vacías; «cuarentena es mejor» sin contexto; ADR sin consecuencias; no explica el freno.", "pts": 5},
            {"id": "c9", "item": "**Caos** detectado y regla nueva con prueba", "verificar": "`docs/caos.md`: qué cambió (con dos números), regla en `validate.py`, y prueba doble: atrapa el caos **y** enero sigue cuadrando.", "rojas": "Dice que «todo bien» porque el código fue 0; regla que rompe enero; no sabe explicar qué cambió.", "pts": 3},
            {"id": "c10", "item": "README, commits y **teardown** verificado", "verificar": "README reproducible. Pídele mostrar S3, Athena (workgroup), Glue e IAM sin recursos de la misión, y que `~/de-lab/factory/` **sigue existiendo**.", "rojas": "Bucket o workgroup aún existentes; borró la fábrica; datos o `.env` en el repositorio.", "pts": 2},
        ],
        "preguntas": [
            {"id": "P4-01", "proyectos": [4], "tipo": "tradeoff",
             "es": "Una fila rompe una regla. ¿Cómo decides entre detener todo, apartarla o dejarla pasar marcada? Dame un caso real de cada una.",
             "en": "A row breaks a rule. How do you decide between stopping everything, quarantining it, or letting it through flagged? Give me a real case for each.",
             "intencion": "Evalúa el **criterio** detrás de fail fast / cuarentena / marcar: quién consume, costo de equivocarse, auditoría.",
             "anclas": {1: "«Siempre la cuarentena» o «depende» sin ejemplos.", 2: "Conoce las tres, pero no las asocia a un contexto; no menciona el costo de equivocarse.", 3: "Da un caso para cada una (pago/contabilidad → parar; analítica diaria → cuarentena con freno; auditoría que exige verlo todo → marcar) y usa sus números del ejercicio (importe que cambia entre modos).", 4: "Además combina modos (marcar en raw y cuarentena en curated), define el umbral con el negocio y qué alerta lo vigila."},
             "errores": ["Pensar que la cuarentena es siempre mejor", "Olvidar que sin alguien que la revise, la cuarentena es un cementerio"],
             "repreguntas": ["¿Quién revisa la cuarentena y cada cuánto?", "¿Qué pasa si el 40 % de las filas cae allí?", "¿Qué ve un dashboard en el modo marcar?"]},
            {"id": "P4-02", "proyectos": [4], "tipo": "escenario",
             "es": "Tu reconciliación dice que raw = curated + cuarentena. ¿Estás seguro de que no se perdió ni se inventó nada? ¿Qué podría esconder esa igualdad?",
             "en": "Your reconciliation says raw = curated + quarantine. Are you sure nothing was lost or invented? What could that equality hide?",
             "intencion": "Evalúa **desconfianza sana** hacia una comprobación: los conteos no prueban que las filas buenas sean las correctas.",
             "anclas": {1: "«Sí, porque suma».", 2: "Sabe que podrían apartarse filas buenas, pero no propone cómo comprobarlo.", 3: "Explica que la igualdad no detecta una regla que aparta filas **buenas** o deja pasar malas en cantidades iguales; por eso compara por motivo, por importe y contra el manifiesto.", 4: "Además propone comprobaciones independientes (otro camino de cálculo, muestreo de filas, tests con datos limpios sin falsos positivos) y monitorea la tendencia del porcentaje."},
             "errores": ["Confundir cuadrar conteos con calidad", "No probar con datos limpios (falsos positivos)"],
             "repreguntas": ["¿Qué pasaría con datos limpios?", "¿Y si el manifiesto estuviera mal?", "¿Cómo lo harías sin manifiesto, en producción?"]},
            {"id": "P4-03", "proyectos": [4], "tipo": "depuracion",
             "es": "En Athena, la columna `quantity` no se puede convertir a entero en un solo archivo, pero ese archivo «se cargó bien». ¿Qué pasó y cómo lo detectas antes de que llegue a un reporte?",
             "en": "In Athena, the `quantity` column can't be cast to integer in just one file, yet that file «loaded fine». What happened and how do you catch it before it reaches a report?",
             "intencion": "Evalúa comprensión del **schema drift**: un CSV leído **por posición** puede desalinearse sin error.",
             "anclas": {1: "«El archivo está dañado».", 2: "Ve que hay una columna distinta, pero no entiende por qué Athena no falló.", 3: "Explica que el SerDe lee por posición, que una columna insertada corre todas las siguientes, y que se detecta comparando encabezados por archivo (o `$path`) y validando tipos antes de publicar.", 4: "Además propone un contrato de esquema con el proveedor, validación de encabezado como paso previo y que cualquier cambio falle ruidosamente o se aísle."},
             "errores": ["Creer que Athena valida el esquema", "Arreglar con un cast sin entender la causa"],
             "repreguntas": ["¿Y si la columna nueva estuviera al final?", "¿Qué cambia si el archivo fuera Parquet?", "¿Qué pondrías en el contrato?"]},
            {"id": "P4-04", "proyectos": [4], "tipo": "concepto",
             "es": "¿Por qué probaste tu validador con datos que tú mismo inventaste, con la respuesta anotada? ¿Qué ganaste frente a probarlo con datos reales?",
             "en": "Why did you test your validator with data you made up yourself, with the answers written down? What did you gain compared to real data?",
             "intencion": "Evalúa el valor de los **datos sintéticos con respuesta conocida** y su límite (solo prueba lo que sembraste).",
             "anclas": {1: "«Porque no tenía datos reales».", 2: "Dice que sirve para probar, sin hablar de la respuesta conocida.", 3: "Explica determinismo (reproducir), respuesta conocida (medir falsos positivos y negativos) y control de qué defectos hay; reconoce que lo real tendrá defectos que no sembró.", 4: "Además propone mezclar sintéticos con muestras reales anonimizadas, tests de regresión con la semilla y un catálogo de defectos que crece con cada incidente."},
             "errores": ["Creer que pasar tus propios tests prueba que el validador es perfecto", "No distinguir falso positivo de falso negativo"],
             "repreguntas": ["¿Qué defecto real no sembraste?", "¿Cómo detectarías un falso positivo?", "¿Para qué sirve la semilla en un test?"]},
            {"id": "P4-05", "proyectos": [4], "tipo": "tradeoff",
             "es": "Tu freno detiene todo si se aparta más del 10 %. Hoy se aparta el 5 %. ¿Cómo eliges ese umbral y qué haces si el freno se activa a las 3 a.m.?",
             "en": "Your circuit breaker stops everything if more than 10% is set aside. Today it's 5%. How do you choose that threshold, and what do you do when it trips at 3 a.m.?",
             "intencion": "Evalúa criterio operativo: **umbral, alerta y respuesta** (el freno es una señal, no una cirugía).",
             "anclas": {1: "«Pongo un número cualquiera».", 2: "Elige el umbral con intuición; no dice a quién avisa.", 3: "Lo deriva de la historia (rechazo habitual + margen), distingue «problema de filas» de «problema del proveedor», define alerta, quién responde y que **no** se relaja el umbral para «hacerlo pasar».", 4: "Además propone umbrales por tipo de defecto, métricas de tendencia, un runbook y un reproceso seguro cuando llegue el arreglo."},
             "errores": ["Subir el umbral para que pase", "No tener a quién avisar"],
             "repreguntas": ["¿Qué harías si el 100 % de la cuarentena es un solo motivo?", "¿El umbral es técnico o de negocio?", "¿Cómo reprocesas después?"]},
            {"id": "P4-06", "proyectos": [4], "tipo": "diseno",
             "es": "Tienes dos filas con el mismo `order_id`: una idéntica y otra con la hora distinta. ¿Cuál conservas, cuál apartas y cómo lo decides?",
             "en": "You have two rows with the same `order_id`: one identical and one with a different timestamp. Which do you keep, which do you set aside, and how do you decide?",
             "intencion": "Evalúa la **deduplicación** y el reconocimiento de que «la primera» no siempre es la correcta.",
             "anclas": {1: "«Borro una y listo».", 2: "Conserva la primera sin cuestionar; no distingue exacta de casi duplicada.", 3: "Distingue duplicado exacto (seguro descartar) de casi duplicado (puede ser una corrección: ¿cuál es más reciente?), conserva el motivo y pregunta al negocio o al proveedor.", 4: "Además propone una regla explícita (última versión gana con un `updated_at`), la prueba con datos y que el resultado sea idempotente aunque cambie el orden de llegada."},
             "errores": ["Asumir que la primera fila es la buena", "Eliminar sin dejar rastro"],
             "repreguntas": ["¿Qué pasa si los archivos llegan en otro orden?", "¿Cómo lo harías en SQL?", "¿Qué pasa con el importe si cambió?"]},
            {"id": "P4-07", "proyectos": [4], "tipo": "depuracion",
             "es": "Aparecen importes negativos. ¿Son un error? ¿Cómo lo averiguas antes de apartarlos?",
             "en": "Negative amounts show up. Are they errors? How do you find out before setting them aside?",
             "intencion": "Evalúa que las **reglas vienen del negocio**, no del ingeniero.",
             "anclas": {1: "«Son errores, los borro».", 2: "Duda, pero decide sin preguntar.", 3: "Pregunta al negocio (¿hay devoluciones?), mira si otras columnas apoyan (`status = refunded`), cuantifica cuántas son y deja la regla **documentada** y reversible.", 4: "Además propone modelar la devolución como un tipo de evento propio, avisar cuando cambie su proporción y versionar la regla."},
             "errores": ["Decidir sin consultar", "Perder información al borrar"],
             "repreguntas": ["¿Qué estado tienen esas filas?", "¿Cambia el total que ve finanzas?", "¿Cómo versionas una regla?"]},
            {"id": "P4-08", "proyectos": [4], "tipo": "escenario",
             "es": "Mañana el proveedor renombra una columna y añade otra. ¿Qué hace hoy tu pipeline y qué debería hacer?",
             "en": "Tomorrow the vendor renames a column and adds a new one. What does your pipeline do today, and what should it do?",
             "intencion": "Evalúa **contratos de datos** y la política ante cambios de esquema (mapear, aislar o fallar).",
             "anclas": {1: "«Se rompería» sin matices.", 2: "Sabe que se rompe o se corre, pero no distingue renombre de columna extra.", 3: "Explica qué hace su validador (mapea `total_amount`, avisa de la columna extra) y por qué fue una **decisión explícita** con el proveedor; propone fallar si faltan columnas.", 4: "Además propone un contrato versionado, pruebas de contrato en CI, alertas sobre el encabezado y un plan para cambios que no son compatibles."},
             "errores": ["Mapear en silencio", "Confiar en que el proveedor avisará"],
             "repreguntas": ["¿Cuándo preferirías fallar?", "¿Qué pasa si el orden de columnas cambia sin renombrar?", "¿Dónde se documenta el acuerdo?"]},
            {"id": "P4-09", "proyectos": [4], "tipo": "conducta",
             "es": "Tu validador dio código 0 y aun así el dashboard está mal. ¿Cómo lo investigas y qué le dices a Camila?",
             "en": "Your validator exited with 0 and yet the dashboard is wrong. How do you investigate and what do you tell Camila?",
             "intencion": "Evalúa **honestidad técnica** y método ante un fallo que el propio sistema no vio (ligado al caos).",
             "anclas": {1: "«Mi código está bien, el dashboard falla».", 2: "Investiga, pero sin método ni comunicación.", 3: "Perfila por archivo y por día, compara con el periodo anterior, encuentra la anomalía, **admite** que las reglas por fila no la veían, añade una regla de conjunto y lo comunica con cifras.", 4: "Además propone monitoreo de distribuciones, una postmortem sin culpables y pruebas de regresión que incluyan este caso."},
             "errores": ["Defender el validador antes de investigar", "No comunicar la limitación"],
             "repreguntas": ["¿Qué regla de conjunto añadirías?", "¿Cómo evitas falsos positivos?", "¿Cuándo avisas al negocio?"]},
            {"id": "P4-10", "proyectos": [4], "tipo": "concepto",
             "es": "¿Por qué dejas intacta la capa raw y guardas en la cuarentena la línea original, el archivo y el número de línea?",
             "en": "Why do you leave the raw layer untouched and keep the original line, file and line number in quarantine?",
             "intencion": "Evalúa **trazabilidad** y la capacidad de reprocesar sin volver a pedir los datos.",
             "anclas": {1: "«Por si acaso».", 2: "Habla de guardar copias, sin explicar el reproceso.", 3: "Explica auditoría (qué llegó), reproceso (arreglar una regla y volver a correr) y diagnóstico (encontrar el origen); ve que la cuarentena sin motivo no sirve.", 4: "Además razona costos de almacenamiento, retención, datos sensibles en la cuarentena y cómo evitar que se vuelva un cementerio."},
             "errores": ["Transformar en raw", "Guardar solo el motivo sin la fila"],
             "repreguntas": ["¿Cuánto tiempo guardarías la cuarentena?", "¿Hay datos sensibles ahí?", "¿Cómo reprocesas una fila?"]},
            {"id": "P4-11", "proyectos": [4], "tipo": "tradeoff",
             "es": "Validaste con Python estándar y perfilaste con SQL. ¿Cuándo usarías pandas o Polars, y cuándo seguiría siendo mejor SQL o Python simple?",
             "en": "You validated with plain Python and profiled with SQL. When would you use pandas or Polars, and when would plain SQL or plain Python still be better?",
             "intencion": "Evalúa elección de herramienta por volumen, claridad y riesgo (p. ej., `N/A` leído como nulo).",
             "anclas": {1: "«pandas siempre».", 2: "Menciona rendimiento, sin ejemplos propios.", 3: "Justifica Python estándar (decenas de miles de filas, cada regla a la vista, control de tipos) y SQL (cerca de los datos); sabe cuándo el volumen pide pandas/Polars; conoce la trampa de las conversiones automáticas.", 4: "Además razona memoria, validación en el motor (SQL) frente a antes de cargar, y pruebas unitarias por regla."},
             "errores": ["Elegir por moda", "Ignorar conversiones automáticas de tipos"],
             "repreguntas": ["¿A cuántas filas cambiarías?", "¿Dónde pondrías la validación en un ELT?", "¿Qué hace pandas con el texto `N/A`?"]},
            {"id": "P4-12", "proyectos": [4], "tipo": "diseno",
             "es": "Quieres que el proveedor mande datos mejores. ¿Qué pondrías en un contrato de datos, con qué medidas y qué haces si lo incumple?",
             "en": "You want the vendor to send better data. What would you put in a data contract, with what metrics, and what do you do if they breach it?",
             "intencion": "Evalúa **contratos de datos** como herramienta de gobierno (esquema, formatos, tolerancias, responsables).",
             "anclas": {1: "«Les pido que no se equivoquen».", 2: "Habla de formato, sin tolerancias ni responsables.", 3: "Lista esquema y tipos, formato de fechas e importes, claves, tolerancia de rechazo, frecuencia y responsable; usa las cifras de su cuarentena como evidencia al hablar con el proveedor.", 4: "Además propone versionado, pruebas automáticas del contrato, SLAs y un proceso de cambio acordado."},
             "errores": ["Un contrato sin medidas", "No tener evidencia para el proveedor"],
             "repreguntas": ["¿Qué porcentaje aceptarías?", "¿Quién firma?", "¿Cómo mides el cumplimiento?"]},
        ],
        "cartas": [
            {"titulo": "Fechas al revés", "giro": "Desde el lunes, el proveedor manda las fechas como MM/DD/AAAA, sin avisar.", "pregunta": "¿Cómo lo notarías antes de que un dashboard se rompa y qué cambia en tu validador?", "buscar": "Ambigüedad de `05/06`; fechas fuera de ventana como señal; contrato con formato explícito; no adivinar el formato por fila."},
            {"titulo": "Umbral al 1 %", "giro": "Dirección exige que nunca se rechace más del 1 % de las filas.", "pregunta": "Hoy rechazas 5 %. ¿Qué cambias: el umbral, las reglas o el proveedor?", "buscar": "El freno como señal; no relajar reglas para «aprobar»; conversar con el proveedor con evidencia; separar defectos arreglables de los no arreglables."},
            {"titulo": "Reprocesar la cuarentena", "giro": "El negocio decide que los importes negativos son devoluciones válidas.", "pregunta": "¿Cómo reprocesas lo apartado sin duplicar ni tocar lo bueno?", "buscar": "`raw_line` + `run_id`; corrida idempotente; reemplazo por archivo; volver a reconciliar."},
            {"titulo": "Cero filas descartadas", "giro": "Contabilidad dice: «no puedes descartar nada».", "pregunta": "¿Qué modo eliges y cómo proteges a los consumidores?", "buscar": "Modo marcar, `dq_reason`, vistas que filtran por defecto, capa de auditoría; costo de que la calidad pase al consumidor."},
            {"titulo": "Dos proveedores, un esquema", "giro": "Un segundo proveedor manda punto y coma y coma decimal.", "pregunta": "¿Dónde conviertes y cómo lo pruebas?", "buscar": "Adaptador en el borde por proveedor; pruebas con muestras; el validador no se llena de casos especiales."},
            {"titulo": "El validador pasó, el dashboard no", "giro": "Todo salió con código 0 y un archivo de febrero tiene importes 100 veces más grandes.", "pregunta": "¿Qué regla de conjunto añades y cómo evitas falsos positivos?", "buscar": "Perfil por archivo, comparación con el catálogo, estadísticas por periodo, tolerancias; prueba que enero sigue limpio."},
        ],
        "clave": [
            {"titulo": "Estado de verificación (léelo primero)", "md": """- Esta guía se escribió **sin ejecutar** el código, el SQL ni los comandos. Las cifras de abajo se **derivan a mano** de las fórmulas (no son una salida medida).
- **Antes de tu primera reunión**: corre la fábrica y el validador de `referencia` con los valores por defecto y comprueba que coinciden con la sección «Cifras derivables».
- En Athena, confirma sobre todo: que `date_parse` devuelve `NULL` (con `try`) para fechas imposibles como `2024-02-30` (si Athena fuera permisivo, la verdad es el validador de Python); que `"$path"` funciona en tu workgroup; y el serializador JSON de la tabla de cuarentena."""},
            {"titulo": "Cifras derivables (valores por defecto: 20 000 pedidos, 2 000 clientes, 150 productos, 31 días, `--rate 0.005`, semilla 42)", "md": """- **Archivos de pedidos:** 5 (días 1–7, 8–14, 15–21, 22–28 y 29–31). El último trae el esquema distinto.
- **Filas por defecto:** `round(0,005 × 20 000)` = **100** por defecto de pedidos; **10** por defecto de clientes; `max(1, round(0,75))` = **1** por defecto de productos.
- **Defectos que apartan filas (9):** `null_customer_id`, `null_product_id`, `date_impossible`, `date_out_of_range`, `amount_text`, `amount_negative`, `amount_mismatch`, `orphan_customer`, `orphan_product` → **900** filas. **Duplicados** (`dup_exact` + `dup_near`) → **200** filas añadidas. **Arreglables** (`date_format_mixed` + `status_dirty`) → **200** filas que se quedan.
- **Pedidos:** raw **20 200** · cuarentena **1 100** (≈ **5,45 %**) · curated **19 100**.
- **Clientes:** 2 010 filas (10 repetidas), 10 sin email. **Productos:** 150 filas (1 categoría sucia, 1 precio inválido).
- **Freno:** con el umbral por defecto (10 %) el código es 0; con `--max-bad-pct 3` el código es **1** y no hay carpeta `curated`.
- **Importe total de curated:** **no hay cifra fija**; depende del orden de llamadas al generador aleatorio de **su** implementación. La verdad es **su** `MANIFEST.json`: debe coincidir con `report.json` y con Athena.
- Con otros parámetros aplica las mismas fórmulas."""},
            {"titulo": "Contrato de la fábrica (para comprobar rápido su implementación y la de la M05)", "md": """- Archivo: `~/de-lab/factory/delab_factory.py`. Comando `generate --out DIR [--seed 42 --orders 20000 --customers 2000 --products 150 --start 2024-01-01 --days 31 --defects all|none|lista --rate 0.005]`.
- Salida: `orders/orders_part_NN.csv` (una por semana), `customers/customers_page_NNN.json` (500 por página), `products/products.parquet`, `MANIFEST.json`.
- Nombres de defecto **fijos**: `dup_exact`, `dup_near`, `null_customer_id`, `null_product_id`, `date_impossible`, `date_out_of_range`, `date_format_mixed`, `amount_text`, `amount_negative`, `amount_mismatch`, `status_dirty`, `orphan_customer`, `orphan_product`, `schema_drift`, `cust_dup_id`, `cust_null_email`, `prod_category_dirty`, `prod_bad_price`.
- Pruebas en vivo: misma semilla → misma huella; otra semilla → otra; `--defects none` → sin defectos y con los mismos pedidos limpios que `all`.
- Si falta algún elemento del contrato (otra ruta, otro nombre), la M05 se romperá: pídele que lo corrija."""},
            {"titulo": "Motivos de cuarentena y su regla", "md": """| Motivo | Regla |
|---|---|
| `null_customer_id`, `null_product_id` | Llave vacía (o solo espacios) |
| `date_impossible` | No se lee ni en ISO ni en `DD/MM/AAAA HH:MM` |
| `date_out_of_range` | Fecha válida fuera de `[start, end)` |
| `amount_text`, `amount_negative` | No es un número · es menor que 0 |
| `amount_mismatch` | `cantidad × precio ≠ importe` |
| `orphan_customer`, `orphan_product` | La llave no existe en la dimensión |
| `dup_exact`, `dup_near` | `order_id` ya visto: fila idéntica o con otros valores |

**Arreglos** (no apartan): `date_format_mixed` (formato del proveedor) y `status_dirty` (mayúsculas o espacios). **Esquema:** `total_amount` → `amount` y la columna `channel` se ignora (acuerdo con el proveedor, declarado en el ticket de la guía)."""},
            {"titulo": "El caos: receta y qué esperar (hazlo en tu computador, con la referencia)", "md": """1. Genera la base: `uv run python delab_factory.py generate --out chaos_base --seed 42 --start 2024-02-01 --days 29 --orders 6000 --defects none` (misma semilla = mismo catálogo de productos que el del estudiante).
2. Aplica **una** mutación: `uv run python chaos_mutate.py --src chaos_base/orders --dst chaos_out/orders --mutation cents|copy_file|swap_columns`.
3. Comprime `chaos_out/orders` en un `.zip` y envíalo por un canal que no sea GitHub. **No le digas qué cambiaste.**

| Mutación | Qué hace | Qué debe pasar |
|---|---|---|
| `cents` | El archivo 3 trae `unit_price` y `amount` en **centavos** (×100), coherentes entre sí | Ninguna regla de fila protesta: código **0**. Se ve en el promedio por archivo (≈ 100×) o con una regla contra el **catálogo** de precios |
| `copy_file` | `orders_part_02.csv` llega **dos veces** (copia exacta con otro nombre) | Todas las filas del duplicado salen `dup_exact`; ≈ 19 % de rechazo → **el freno se activa**, código 1 |
| `swap_columns` | En el archivo 4, los valores de `quantity` y `unit_price` están **intercambiados** con el encabezado intacto | Casi todo el archivo sale `quantity_invalid`; el freno se activa |

**Buena respuesta:** explica **qué** cambió con dos números (por ejemplo, promedio de importe por archivo), añade una regla y la prueba contra **enero limpio** (sin falsos positivos). **Trampa:** una regla «el precio debe ser igual al del catálogo» debe **ignorar** los productos con precio inválido (`prod_bad_price`), o aparta pedidos buenos de enero y rompe la reconciliación."""},
            {"titulo": "Trampas conocidas de esta misión", "md": """- **Athena lee los CSV por posición:** con la columna `channel` en medio del último archivo, `quantity`, `unit_price`, `amount` y `status` quedan corridos. Es **la** lección de «esquema distinto» (aparece en P4 del perfilado).
- **`OpenCSVSerDe` y los vacíos:** según el caso entrega `''` o `NULL`; por eso las consultas usan `nullif(trim(x), '')`.
- **Fechas del proveedor `DD/MM/AAAA`:** son ambiguas cuando el día es ≤ 12 (`05/06`). La guía fija el formato por contrato; pregúntale qué pasaría sin él.
- **pandas** convierte el texto `N/A` en nulo (en la M01 ya sale con las zonas): por eso se valida con la biblioteca estándar.
- **`aws s3 sync --delete`** borra del destino lo que no está en el origen: comprueba que apunta al **prefijo** correcto (`curated/orders/`, no el bucket).
- **El modo `flag`** deja `dq_reason` y valores nulos en curated; sumar `amount` sin filtrar infla o distorsiona el total.
- **El freno** impide publicar curated pero sí escribe la cuarentena: sirve para diagnosticar.
- **Windows:** las rutas con `~` y los pipes funcionan en Git Bash; `jq` recién instalado necesita una terminal nueva. Los archivos se escriben como bytes para que sean idénticos en macOS y en Windows.
- **Parquet y Athena:** si `HIVE_BAD_DATA` aparece en `curated_orders`, compara el esquema del archivo (timestamp en microsegundos, decimales 10,2 y 12,2) con la tabla."""},
        ],
        "soluciones": [
            {"titulo": "Qué hacer con una fila mala", "d": "- **Cuarentena con freno** (referencia): lo bueno llega, lo malo queda con rastro y el freno protege.\n- **Fallar todo:** válido cuando un dato malo es peor que un dato tarde (pagos, regulación).\n- **Marcar y pasar:** válido con auditoría que exige ver todo, si el consumidor filtra la bandera.\n- **No es válido:** borrar sin rastro o decidir sin saber quién consume."},
            {"titulo": "Duplicados", "d": "- **Conservar la primera por `order_id`** (referencia): simple y determinista si el orden es estable.\n- **Conservar la última versión** con un campo de fecha de actualización: más correcto si el proveedor manda correcciones.\n- `DISTINCT` solo resuelve los **exactos**; los casi duplicados requieren una regla de negocio."},
            {"titulo": "Esquema cambiante", "d": "- **Mapear** columnas conocidas y avisar de las extra (referencia, con acuerdo del proveedor).\n- **Fallar** si falta una columna obligatoria.\n- **Aislar** el archivo en cuarentena entero: válido si no se puede confiar en el formato."},
            {"titulo": "Dónde validar", "d": "- **Antes de cargar** (referencia: Python): control total, más lento con volumen.\n- **En el motor** (SQL tras cargar todo como texto): cerca de los datos, escalable.\n- Mezclar: lo estructural fuera (esquema), lo de negocio dentro (reglas)."},
        ],
        "referencia": [
            {"archivo": "delab_factory.py", "lang": "python", "code": ref("delab_factory.py")},
            {"archivo": "validate.py", "lang": "python", "code": ref("validate.py")},
            {"archivo": "reconcile.py", "lang": "python", "code": ref("reconcile.py")},
            {"archivo": "chaos_mutate.py", "lang": "python", "code": ref("chaos_mutate.py")},
            {"archivo": "policy.json", "lang": "json", "code": POLICY},
            {"archivo": "sql/01_raw_tables.sql", "lang": "sql", "code": ref("sql/01_raw_tables.sql")},
            {"archivo": "sql/02_profile.sql", "lang": "sql", "code": ref("sql/02_profile.sql")},
            {"archivo": "sql/03_curated_quarantine.sql", "lang": "sql", "code": ref("sql/03_curated_quarantine.sql")},
            {"archivo": "sql/04_reconcile.sql", "lang": "sql", "code": ref("sql/04_reconcile.sql")},
        ],
        "pistas": [
            "Empieza con: «ejecuta tu fábrica dos veces y compara la huella». Si no lo hizo, pídelo **en vivo**.",
            "Pídele `docs/hallazgos.md` y revisa en `git log` que es **anterior** a `validate.py`. Un perfilado copiado del manifiesto no vale.",
            "Ejecuta su validador con datos limpios (`--defects none`): si aparta filas, tiene **falsos positivos**.",
            "Pide el modo `--on-bad fail`, el modo `flag` y `--max-bad-pct 3`; revisa los códigos de salida y qué se publica.",
            "Pregúntale por su peor `DIF` de `reconcile.py` y qué aprendió; si nunca tuvo uno, probablemente no lo ejecutó de verdad.",
            "Para el caos, **elige una mutación** y no la reveles. Después pide la evidencia numérica y la regla nueva con su prueba contra enero.",
            "Carta recomendada para cerrar: **El validador pasó, el dashboard no** (une reglas por fila, perfil y conjunto). Verifica al final que `~/de-lab/factory/` sigue existiendo: la M05 la usará.",
        ],
    },
}
