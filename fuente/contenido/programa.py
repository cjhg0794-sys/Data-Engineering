# -*- coding: utf-8 -*-
"""Configuración del programa: lo que ve el estudiante (ESTUDIANTE) y lo que solo ve el evaluador (EVALUADOR)."""


# --------------------------------------------------------------------------------------------------
# Dónde se ejecuta cada cosa. Cada bloque de código o de pasos de una misión declara su lugar con
# "donde": <clave>. El build exige que exista; la interfaz lo muestra como una etiqueta de color.
LUGARES = {
    "local": {"i": "💻", "t": "Tu terminal", "d": "La terminal de **tu computador** (no la de AWS). En VS Code: *Terminal → New Terminal*. En Windows, usa **Git Bash**. Aquí van casi todos los comandos."},
    "powershell": {"i": "🪟", "t": "PowerShell (solo Windows)", "d": "Solo para **instalar** herramientas en Windows (menú Inicio → PowerShell). Después usa Git Bash para todo lo demás."},
    "archivo": {"i": "📄", "t": "Archivo de tu proyecto", "d": "Se guarda en un archivo de tu carpeta, con VS Code. **No** se pega en ninguna terminal."},
    "aws": {"i": "☁️", "t": "Consola de AWS", "d": "En el **navegador**, dentro de la consola web de AWS: clics y campos para pegar."},
    "athena": {"i": "🔎", "t": "Editor de Athena", "d": "Consola de AWS → Athena → *Query editor*. Se pega y se ejecuta ahí."},
    "postgres": {"i": "🐘", "t": "PostgreSQL (RDS)", "d": "SQL que se ejecuta en tu base **PostgreSQL**, enviado desde tu script de Python."},
    "snowflake": {"i": "❄️", "t": "Worksheet de Snowflake", "d": "En la web de Snowflake, en una hoja de trabajo SQL."},
    "databricks": {"i": "🧱", "t": "Databricks", "d": "En tu workspace de Databricks: un notebook o el editor SQL."},
    "github": {"i": "🐙", "t": "GitHub (web)", "d": "En **github.com**, en el navegador."},
    "url": {"i": "🔗", "t": "Dirección web", "d": "Una URL: se abre en el navegador o la usa un script. No se escribe en una terminal."},
    "salida": {"i": "👀", "t": "Salida esperada", "d": "Lo que **deberías ver** como resultado. No se escribe ni se pega: sirve para comparar con lo tuyo."},
}

EMPEZAR = {
    "titulo": "Antes de empezar",
    "lead": "Léelo una vez (10 minutos). Te dice **qué vas a preparar**, cómo cuidar tu dinero y **dónde se escribe cada comando**. La preparación completa es la *Sala de máquinas* (≈ 3–4 horas).",
    "secciones": [
        {"id": "preparas", "titulo": "1 · Qué vas a preparar", "bloques": [
            {"t": "txt", "md": "No necesitas saber AWS, Snowflake, Databricks, Airflow, dbt ni Git: **se aprenden construyendo**. Con Python y SQL básicos alcanza. Si algo te frena, pregunta a tu tutora IA o a tu evaluador, anota la duda y sigue."},
            {"t": "tabla", "cols": ["Qué", "Para qué sirve", "Costo"], "filas": [
                ["☁️ **Cuenta de AWS**", "Guardar datos (S3), consultarlos (Athena) y controlar permisos (IAM). Es la base de casi todo el programa.", "Pide tarjeta. Con presupuesto y teardown cuesta centavos o pocos dólares por misión."],
                ["🐙 **Cuenta de GitHub**", "Guardar tu código y compartirlo con tu evaluador.", "Gratis."],
                ["🧱 **Databricks Free Edition**", "Las misiones de lakehouse y streaming (06 y 12).", "Gratis y sin tarjeta, con cuotas."],
                ["❄️ **Snowflake (prueba)**", "Un warehouse en la nube (desde la Misión 02).", "30 días de prueba con créditos. Se activa justo antes de la Misión 02."],
                ["💻 **Herramientas en tu computador**", "VS Code (editor), Git (versiones), uv (Python), AWS CLI (hablar con AWS desde la terminal), GitHub CLI (`gh`) y jq (leer JSON).", "Gratis."],
            ]},
            {"t": "enlaces", "items": [["#/sala", "🛠️ Ir a la Sala de máquinas"], ["#/costos", "💸 Costos y teardown"]]},
        ]},
        {"id": "costos", "titulo": "2 · Cómo no gastar de más", "bloques": [
            {"t": "txt", "md": "- **Presupuesto el primer día.** La Sala te hace crear uno de 10 USD, con aviso por correo, antes de crear nada.\n- **Plan de AWS.** Recomendamos el **Paid plan** (pago por uso con créditos de bienvenida). Las reglas de planes cambian: lee la pantalla de registro y *Billing → Credits*.\n- **Lo que creas, lo borras.** Cada misión termina con una lista de teardown. Lo que se queda encendido (bases de datos, streams) es lo que cobra.\n- **Una región y datos pequeños.** Todo en `us-east-1`, con unos pocos GB: los costos son predecibles.\n- **Mira Billing al día siguiente.** La facturación tarda horas en reflejarse."},
        ]},
        {"id": "lugares", "titulo": "3 · Dónde se escribe cada cosa", "bloques": [
            {"t": "txt", "md": "Cada bloque de código y cada lista de pasos lleva una **etiqueta de color** que dice dónde va. Si dudas, **mira la etiqueta antes de copiar**."},
            {"t": "tabla", "cols": ["Etiqueta", "Dónde es"], "filas": [["@lugar:" + k, v["d"]] for k, v in LUGARES.items()]},
            {"t": "nota", "titulo": "¿Y la terminal de AWS (CloudShell)?", "md": "AWS ofrece una terminal dentro de su consola, llamada *CloudShell*. En este programa **no la usamos**: todos los comandos van en tu terminal local, conectada a AWS con tu perfil (siguiente sección)."},
            {"t": "nota", "titulo": "Windows y macOS", "md": "En **macOS** usa la terminal de VS Code. En **Windows**, instala Git (trae *Git Bash*) y usa **Git Bash** para todo el programa; PowerShell solo sirve para la instalación inicial. Así los comandos son los mismos para todos."},
        ]},
        {"id": "conexion", "titulo": "4 · Cómo se conecta tu terminal con AWS", "bloques": [
            {"t": "txt", "md": "Tu terminal **no guarda llaves** de AWS. Inicia sesión en el navegador (SSO) y recibe una credencial **temporal** (8 horas) para un *perfil* llamado `admin`. El perfil se crea **una sola vez**; el inicio de sesión se repite cuando caduca."},
            {"t": "code", "lang": "bash", "donde": "local", "titulo": "Los tres comandos que más usarás con AWS", "code": "aws configure sso                              # UNA sola vez (lo haces en la Sala)\naws sso login --profile admin                  # cada día, o cuando veas \"Token has expired\"\naws sts get-caller-identity --profile admin    # ¿con quién hablo? Debe mostrar tu cuenta"},
            {"t": "code", "lang": "bash", "donde": "local", "titulo": "Arranque de sesión: cada vez que te sientes a trabajar", "code": "cd ~/de-lab                       # tu carpeta de trabajo\naws sso login --profile admin     # se abre el navegador; confirma\nexport AWS_PROFILE=admin          # esta terminal usará el perfil admin\naws sts get-caller-identity       # debe mostrar tu cuenta; si falla, repite el login"},
            {"t": "nota", "titulo": "Si algo da AccessDenied o Token expired", "md": "1) Corre `aws sts get-caller-identity`. 2) Si dice *expired*, haz `aws sso login --profile admin`. 3) Si responde otra cuenta o rol, revisa `AWS_PROFILE`. La mayoría de los errores al empezar son de **sesión**, no de código."},
        ]},
        {"id": "orden", "titulo": "5 · Por dónde seguir", "bloques": [
            {"t": "txt", "md": "1. **Sala de máquinas**: tu terminal, GitHub y Git; AWS seguro; Databricks y Snowflake; y un calentamiento con S3.\n2. **Misión 01 · Taxi City**: tu primer pipeline de punta a punta.\n3. Las demás misiones siguen un orden pensado, pero **puedes abrir cualquiera cuando quieras**. Lo que cuenta es completarlas."},
            {"t": "enlaces", "items": [["#/sala", "🛠️ Sala de máquinas"], ["#/p/1", "🚕 Misión 01"], ["#/cli", "⌨️ CLI básico"], ["#/datos", "📦 Datos y descargas"]]},
        ]},
    ],
}

# Fuentes de datos de misiones que todavía no tienen guía (las de las misiones con guía salen de su paquete).
FUENTES_PENDIENTES = [
    {"mision": 6, "nombre": "GH Archive: eventos públicos de GitHub", "url": "https://www.gharchive.org/", "nota": "Un archivo JSON comprimido por hora, con nombres como `2024-01-15-12.json.gz`. La Misión 06 te da el comando exacto y cuántas horas bajar."},
    {"mision": 11, "nombre": "Wikimedia EventStreams: cambios recientes en vivo", "url": "https://stream.wikimedia.org/v2/stream/recentchange", "nota": "Un stream público: no se descarga un archivo, te conectas y lees eventos. Documentación en *wikitech.wikimedia.org → EventStreams*."},
    {"mision": 22, "nombre": "Documentos públicos (manuales y artículos)", "url": "", "nota": "La Misión 22 indica cuáles son y de dónde bajarlos."},
]


ESTUDIANTE = {
    "lugares": LUGARES,
    "empezar": EMPEZAR,
    "fuentes": FUENTES_PENDIENTES,
    "lema": "Cada misión es un ticket de un cliente real. Construyes el pipeline de punta a punta, comparas caminos con tus propios números y lo explicas como en una entrevista.",
    "stack": ["Python", "SQL", "AWS", "Snowflake", "Databricks", "Airflow", "Git/GitHub", "dbt (al final)"],
    "como": [
        {"i": "🎫", "t": "Ticket", "d": "Cada misión empieza con un encargo. Tú decides cómo resolverlo."},
        {"i": "🎯", "t": "Aprender y practicar", "d": "Ves qué vas a aprender y qué vas a repetir hasta que salga solo."},
        {"i": "📡", "t": "Radar de vacantes", "d": "Los términos que más piden las ofertas y salen en entrevistas. Los marcas mientras los usas."},
        {"i": "🧭", "t": "Decisión", "d": "Un punto con 2–3 caminos válidos. Mides, comparas y justificas con números."},
        {"i": "🧹", "t": "Teardown", "d": "Al terminar borras lo que creaste. Cuesta centavos, no sorpresas."},
        {"i": "🗣️", "t": "Reunión", "d": "Te reúnes con tu evaluador, explicas con tus palabras y respondes preguntas abiertas."},
    ],
    "datos": {
        "lead": "No necesitas datos reales de nadie. Cada misión dice de dónde salen los suyos, y casi siempre los puedes volver a generar.",
        "items": [
            {"i": "🌐", "t": "Públicos y reales", "d": "Viajes de taxis y clima (M01), eventos de GitHub (M06), cambios de Wikimedia en vivo (M11) y documentos públicos (M22). Sucios, grandes y gratis."},
            {"i": "🏭", "t": "Sintéticos con respuesta conocida", "d": "En la M04 construyes tu **Data Factory**: genera datos con defectos a propósito y un manifiesto con la respuesta correcta. Después la amplías con una API que falla y un simulador de eventos."},
            {"i": "🛡️", "t": "Nunca datos reales de personas", "d": "Si un ejercicio necesita nombres, correos o pagos, son inventados. Los datos de trabajo no van al repositorio (para eso existe el `.gitignore`)."},
        ],
    },
    "reglas": [
        {"i": "🛠️", "t": "Primero lo haces, luego lo entiendes", "d": "Aquí se aprende construyendo. Si algo no se entiende, se construye otra vez distinto."},
        {"i": "🔀", "t": "Siempre hay más de un camino", "d": "Antes de elegir, escribe 3 alternativas. Dos resultados distintos con costos distintos son la lección, no un error."},
        {"i": "📏", "t": "Mide antes de opinar", "d": "“Es más rápido” no vale. “Escaneó 12 MB contra 160 MB” sí."},
        {"i": "🔐", "t": "Cero llaves en el código", "d": "Ni en el repo, ni en un notebook, ni en un chat. Usas SSO, roles y variables de entorno."},
        {"i": "💸", "t": "Si lo creas, lo borras", "d": "Cada misión termina con un teardown. Lo que no se borra, cobra."},
        {"i": "🤖", "t": "La IA es tu tutora, no tu piloto", "d": "Úsala para entender y revisar. Si no puedes explicarlo sin ella en la reunión, no cuenta como aprendido."},
    ],
    "temporadas": [
        {"n": 1, "nombre": "Cimientos", "lema": "Batch de punta a punta en la nube: guardar, consultar, orquestar y no romper con datos sucios."},
        {"n": 2, "nombre": "Lakehouse y modelado", "lema": "Capas medallion, historia de los datos (SCD/CDC) y elegir el motor adecuado para cada trabajo."},
        {"n": 3, "nombre": "Streaming y escala", "lema": "Eventos, ventanas, fallas masivas de APIs y qué hacer cuando el dato “sería” enorme."},
        {"n": 4, "nombre": "Producción", "lema": "Observabilidad, contratos de datos, seguridad y privacidad, costos y migraciones."},
        {"n": 5, "nombre": "Plataforma y arquitectura", "lema": "Frameworks reutilizables, GenAI, dbt y arquitectura cloud con los servicios más usados."},
    ],
    "modalidades": {
        "guiada": {"nombre": "Construir guiado", "icono": "🧱", "descr": "Te acompañan paso a paso, con pistas bajo demanda."},
        "completar": {"nombre": "Completar huecos", "icono": "🧩", "descr": "Recibes el esqueleto; tú escribes las piezas importantes."},
        "refactor": {"nombre": "Refactorizar", "icono": "🔧", "descr": "Código que funciona pero huele mal: lo dejas listo para producción."},
        "depurar": {"nombre": "Depurar", "icono": "🐞", "descr": "Algo falla o devuelve números raros. Encuentras la causa."},
        "optimizar": {"nombre": "Optimizar", "icono": "⚡", "descr": "Mismo resultado, menos tiempo o menos costo. Con mediciones."},
        "incidente": {"nombre": "Incidente", "icono": "🚨", "descr": "Hay una falla en “producción”. Diagnosticas, arreglas y escribes el postmortem."},
        "comparar": {"nombre": "Comparar (ADR)", "icono": "⚖️", "descr": "Pruebas varias opciones y registras tu decisión con números."},
        "diseno": {"nombre": "Diseñar primero", "icono": "📐", "descr": "Dibujas y defiendes la solución antes de construirla."},
        "caos": {"nombre": "Caos", "icono": "🌪️", "descr": "Rompemos cosas a propósito (API caída, datos tardíos) para ver cómo reacciona tu pipeline."},
        "seguridad": {"nombre": "Revisión de seguridad", "icono": "🔐", "descr": "Buscas qué podría filtrarse o abusarse y lo cierras."},
        "migrar": {"nombre": "Migrar", "icono": "🚚", "descr": "Mueves algo viejo a un diseño moderno sin romper a nadie."},
        "consultoria": {"nombre": "Consultoría", "icono": "💼", "descr": "Un cliente con requisitos ambiguos. Preguntas, propones y presentas."},
        "jefe": {"nombre": "Jefe de temporada", "icono": "⭐", "descr": "Integra todo lo de la temporada en un pipeline grande."},
    },
    "tipos": {
        "prep": "Preparación",
        "batch": "Batch",
        "stream": "Streaming",
        "hibrido": "Batch + streaming",
        "diseno": "Diseño de arquitectura",
        "ops": "Operación",
    },
    "regla3": """Antes de construir, escribe **3 alternativas**: la que harías tú, la más simple posible y la más “enterprise”.

Luego completa esta frase y guárdala en tu README:

> Elijo **A** porque ___. Cambiaría a **B** si ___ (volumen, costo, latencia, equipo, seguridad).

Si no puedes completar el “cambiaría a B si…”, todavía no entiendes el trade-off.""",
    "brujula": [
        {"i": "🧱", "t": "Datos", "q": ["¿Cuál es el **grano** de cada tabla (una fila = qué)?", "¿Qué pasa si llega vacío, duplicado, tarde o con otro formato?", "¿Quién produce este dato y quién lo va a consumir?"]},
        {"i": "🔁", "t": "Repetición", "q": ["¿Qué pasa si corro esto dos veces seguidas?", "¿Y si falla a la mitad? ¿Queda algo a medias?", "¿Cómo haría un backfill de hace 3 meses sin duplicar?"]},
        {"i": "⏱️", "t": "Tiempo", "q": ["¿Qué tan fresco necesita estar el dato de verdad? ¿Quién lo pidió y para qué?", "¿Batch, micro-batch o streaming? ¿Qué cuesta cada nivel de frescura?", "¿Cuál es la fecha del evento y cuál la de procesamiento?"]},
        {"i": "📈", "t": "Escala", "q": ["¿Qué se rompe primero si el volumen crece 100 veces?", "¿Este trabajo cabe en una sola máquina? ¿Hasta cuándo?", "Si asumo big data, ¿qué cambio y qué dejo igual?"]},
        {"i": "💸", "t": "Costo", "q": ["¿Qué paga más aquí: almacenamiento, cómputo, consultas o transferencia?", "¿Cómo lo mediría con números reales?", "¿Qué apagaría hoy sin que nadie lo note?"]},
        {"i": "🔐", "t": "Seguridad", "q": ["¿Quién puede ver o borrar qué? ¿Es el mínimo necesario?", "¿Hay datos personales (PII)? ¿Dónde viajan y dónde se guardan?", "Si se filtra esta credencial, ¿qué daño hace y cómo la roto?"]},
        {"i": "🚨", "t": "Fallas", "q": ["¿Cómo me entero antes que el usuario?", "A las 3 a.m. falla un paso: ¿qué miro primero y cuál es el runbook?", "¿Qué falla es peor: la que para el pipeline o la que deja pasar datos malos?"]},
        {"i": "🧭", "t": "Alternativas", "q": ["¿De qué otra forma resolvería lo mismo? ¿Cuándo sería mejor esa?", "¿Qué elegiría un equipo de 3 personas y qué uno de 30?", "¿Qué decisión de hoy sería cara de cambiar dentro de un año?"]},
    ],
    "cli": [
        {"grupo": "Moverte y mirar", "cmds": [
            {"que": "¿Dónde estoy? ¿Qué hay aquí?", "cmd": "pwd\nls -lh", "nota": "`-l` lista con detalle; `-h` muestra tamaños legibles."},
            {"que": "Crear carpetas y entrar", "cmd": "mkdir -p proyecto/datos\ncd proyecto/datos", "nota": "`-p` crea también las carpetas intermedias."},
            {"que": "Espiar un archivo sin abrirlo entero", "cmd": "head -n 5 archivo.csv\ntail -n 5 archivo.csv\nwc -l archivo.csv", "nota": "Cuenta líneas con `wc -l` antes de cargar nada."},
            {"que": "Buscar texto y ver tamaños", "cmd": "grep -i \"error\" log.txt\ndu -sh datos/", "nota": "`grep -i` ignora mayúsculas."},
        ]},
        {"grupo": "Descargar y revisar", "cmds": [
            {"que": "Ver el tamaño de un archivo remoto sin bajarlo", "cmd": "curl -sI URL | grep -i content-length", "nota": "`-I` pide solo las cabeceras (HEAD)."},
            {"que": "Descargar", "cmd": "curl -fSL -O URL", "nota": "`-f` falla si el servidor responde error; `-L` sigue redirecciones."},
            {"que": "Mirar JSON bonito", "cmd": "curl -s URL | jq '.' | head -n 20", "nota": "`jq` es la navaja suiza para JSON."},
        ]},
        {"grupo": "Git básico", "cmds": [
            {"que": "Estado y cambios", "cmd": "git status\ngit diff", "nota": "Haz `git status` antes y después de todo."},
            {"que": "Guardar un punto de control", "cmd": "git add -p\ngit commit -m \"Agrega ingesta idempotente de TLC\"", "nota": "`add -p` te deja elegir qué se sube. Mensajes que expliquen el porqué."},
            {"que": "Rama de trabajo y subir", "cmd": "git switch -c feat/ingesta\ngit push -u origin feat/ingesta", "nota": "Una rama por cambio. El Pull Request lo abres en GitHub."},
            {"que": "Historia corta", "cmd": "git log --oneline -n 10", "nota": "Tu historial es parte de la evidencia que revisa el evaluador."},
        ]},
        {"grupo": "AWS CLI básico", "cmds": [
            {"que": "Iniciar sesión sin llaves (SSO)", "cmd": "aws configure sso\naws sso login --profile admin", "nota": "Se hace una vez; después solo `login`. Sin claves en disco."},
            {"que": "¿Quién soy para AWS?", "cmd": "aws sts get-caller-identity --profile admin", "nota": "Primer comando cuando algo da “AccessDenied”."},
            {"que": "Listar y copiar en S3", "cmd": "aws s3 ls s3://mi-bucket/raw/ --recursive --human-readable --summarize\naws s3 cp archivo.csv s3://mi-bucket/raw/zonas/", "nota": "`--summarize` te da total de objetos y bytes."},
            {"que": "Sincronizar y borrar con red de seguridad", "cmd": "aws s3 sync ./datos s3://mi-bucket/raw/ --dryrun\naws s3 rm s3://mi-bucket/raw/ --recursive --dryrun", "nota": "`--dryrun` muestra qué haría sin hacerlo. Úsalo siempre antes de borrar."},
            {"que": "Metadatos de un objeto", "cmd": "aws s3api head-object --bucket mi-bucket --key raw/zonas/archivo.csv", "nota": "Tamaño, fecha, cifrado, ETag."},
        ]},
        {"grupo": "Python con uv", "cmds": [
            {"que": "Proyecto nuevo y dependencias", "cmd": "uv init de-lab\ncd de-lab\nuv add requests boto3 pyarrow \"psycopg[binary]\"", "nota": "`uv` crea el entorno virtual y fija versiones en `uv.lock`."},
            {"que": "Ejecutar un script", "cmd": "uv run python ingesta.py", "nota": "Sin activar nada a mano."},
        ]},
    ],
    "cli_intro": "Todos los comandos de esta página se escriben en **tu terminal** (💻), la de tu computador, **no** la de AWS. En VS Code: *Terminal → New Terminal*; en Windows, usa **Git Bash**. Los que empiezan con `aws` usan tu perfil SSO `admin`: si ves `Token has expired`, ejecuta `aws sso login --profile admin`.",
    "cli_reto": """Sin mirar esta página: **descarga el CSV de zonas de taxis, cuenta sus líneas, mira las 3 primeras, súbelo a tu bucket y comprueba su tamaño en S3.** Anota los comandos que usaste en tu README. Lo haces en menos de 5 minutos o repites mañana.""",
    "costos": {
        "lead": "Este programa está diseñado para costar centavos si haces teardown. Lo que de verdad cuesta es olvidar algo encendido.",
        "plan_aws": """Al crear la cuenta de AWS verás dos opciones de plan. Nuestra recomendación para este programa es el **Paid plan** (pago por uso con créditos de bienvenida), no el **Free plan**.

**Por qué:** el *Free plan* termina a los 6 meses o cuando se acaban los créditos, y entonces la cuenta se cierra (hay un periodo corto para actualizar). Además, pasa a *Paid* automáticamente si te unes a AWS Organizations o activas servicios que la crean (IAM Identity Center normalmente lo hace). Con el *Paid plan* conservas los créditos y no hay sorpresas de cierre.

**Lo que haces desde el minuto 1:** crear un **Budget** con alertas por correo y usar la regla de teardown. Las reglas de planes cambian con frecuencia: lee la pantalla de registro y la página *Billing → Credits* antes de decidir.""",
        "reglas": [
            {"i": "🔔", "t": "Alertas antes que nada", "d": "Crea un presupuesto mensual (por ejemplo 10 USD) con avisos al 50 %, 80 % y 100 %. Se hace en la Sala de máquinas."},
            {"i": "🧹", "t": "Teardown al cerrar cada misión", "d": "El cierre de cada misión trae una lista de borrado. Es parte de la nota."},
            {"i": "🕐", "t": "Revisa a las 24 horas", "d": "La facturación tarda en reflejarse. Mira *Billing* o *Cost Explorer* al día siguiente para confirmar que no quedó nada."},
            {"i": "🚧", "t": "Límites duros desde el principio", "d": "Límite de datos escaneados en Athena, *resource monitor* y auto-suspend en Snowflake, y compute pequeño en Databricks."},
            {"i": "🪣", "t": "Datos pequeños, ideas grandes", "d": "Trabajamos con unos pocos GB. Cuando el escenario sería big data, lo **razonas** y lo defiendes, no lo pagas."},
            {"i": "💳", "t": "Si algo cuesta, decides tú", "d": "Si una función premium o el fin de los créditos genera costo, está bien: pero lo decides con el costo a la vista y lo registras en tu ADR."},
        ],
        "kill": [
            {"s": "S3", "cobra": "Almacenamiento (GB-mes) y solicitudes", "apagar": "*Empty* y luego *Delete* del bucket. Revisa también buckets de resultados de Athena."},
            {"s": "Athena", "cobra": "Datos escaneados (≈ 5 USD por TB, mínimo 10 MB por consulta)", "apagar": "Borra el workgroup y las tablas. Una consulta cancelada también cobra lo que alcanzó a escanear."},
            {"s": "Glue Data Catalog / Jobs", "cobra": "Catálogo gratis hasta cierto volumen; crawlers y jobs por tiempo de cómputo", "apagar": "Elimina jobs, crawlers y bases de datos del proyecto."},
            {"s": "Lambda", "cobra": "Invocaciones y tiempo (casi nada a esta escala)", "apagar": "Elimina la función **y su log group** en CloudWatch (el log group sobrevive)."},
            {"s": "Kinesis (Streams / Firehose)", "cobra": "Por hora de stream y por GB ingerido", "apagar": "Elimina streams y delivery streams el mismo día. Es el servicio que más fácil se olvida."},
            {"s": "EventBridge / SQS / SNS", "cobra": "Casi nada, pero acumulan reglas y colas huérfanas", "apagar": "Elimina reglas, colas y topics del proyecto."},
            {"s": "CloudWatch Logs", "cobra": "Ingesta y almacenamiento (retención por defecto: para siempre)", "apagar": "Pon retención de 7 días o elimina los log groups."},
            {"s": "RDS (PostgreSQL)", "cobra": "Por hora de instancia mientras exista (≈ 0,02 USD/h con una `db.t4g.micro`), más almacenamiento y copias de seguridad. **Cobra aunque no la uses**", "apagar": "*Databases → Actions → Delete*; **desmarca** *Create final snapshot* y *Retain automated backups*. Revisa la pestaña *Snapshots* y borra el security group del proyecto. Precios aproximados: confirma en la página de RDS."},
            {"s": "KMS", "cobra": "Cada clave propia ≈ 1 USD al mes, más solicitudes (las claves administradas por AWS no cuestan por existir)", "apagar": "Programa la eliminación de la clave: hay una espera de 7 a 30 días antes del borrado definitivo. Confirma el precio en la página de KMS."},
            {"s": "Secrets Manager", "cobra": "≈ 0,40 USD por secreto al mes, más llamadas a la API", "apagar": "Elimina el secreto. La consola pide una ventana de recuperación (mínimo 7 días); si es solo práctica, puedes forzar el borrado inmediato desde la CLI, sin vuelta atrás."},
            {"s": "Cost Explorer", "cobra": "La consola es gratis; cada solicitud a su API cuesta ≈ 0,01 USD", "apagar": "Nada que borrar. Úsalo en la consola y no llames su API en bucles."},
            {"s": "Snowflake", "cobra": "Créditos mientras un warehouse está activo, más almacenamiento", "apagar": "`ALTER WAREHOUSE ... SUSPEND`, `AUTO_SUSPEND = 60` y *resource monitor*. `DROP DATABASE` al terminar."},
            {"s": "Databricks", "cobra": "Free Edition: sin costo, con cuotas. En planes de pago: DBUs y cómputo cloud", "apagar": "Termina clusters y SQL warehouses; desactiva schedules de jobs."},
            {"s": "MWAA (opcional)", "cobra": "Por hora de entorno: es de lo más caro del programa", "apagar": "Solo si lo pruebas: bórralo el mismo día. Usamos Airflow local por defecto."},
            {"s": "Embeddings y búsqueda vectorial (M22)", "cobra": "Tokens al generar los embeddings, más el índice o almacenamiento de vectores según el servicio que elijas", "apagar": "Elimina el índice, la colección o el endpoint y las credenciales del proveedor. Anota los tokens gastados para calcular el costo por documento."},
            {"s": "IAM / Budgets", "cobra": "Nada", "apagar": "No cuestan, pero borra roles y políticas del proyecto como higiene."},
        ],
    },
    "aws_core": [
        "**S3**: almacenamiento del lake (capas, ciclo de vida, cifrado)",
        "**IAM** + **IAM Identity Center**: roles, políticas, SSO, mínimo privilegio",
        "**KMS** y **Secrets Manager**: cifrado y secretos sin llaves en el código",
        "**Glue**: Data Catalog (y Jobs cuando haga falta)",
        "**Athena**: SQL serverless sobre S3 (Parquet e Iceberg)",
        "**RDS** (PostgreSQL): una base relacional gestionada, para compararla con el lago",
        "**Lambda** y **EventBridge**: cómputo y eventos sin servidores",
        "**SQS** y **SNS**: colas, mensajes fallidos y notificaciones",
        "**Kinesis** (Streams y Firehose): streaming gestionado",
        "**CloudWatch**: logs, métricas, alarmas y dashboards",
    ],
    "aws_concepto": [
        "**VPC**: redes, subredes, endpoints privados (se dibuja y se explica)",
        "**Lake Formation**: permisos finos sobre el catálogo",
        "**MWAA**: Airflow gestionado (se compara, se prueba opcional)",
        "**DMS**: migración y CDC desde bases de datos",
        "**Redshift** y **EMR**: cuándo se eligen frente a Snowflake, Databricks o Athena",
        "**Organizations / Control Tower**: cuentas separadas por entorno",
    ],
}


EVALUADOR = {
    "evaluador_lead": "Tu trabajo no es tomar un examen: es conversar con alguien que está construyendo criterio. Pregunta en abierto, calla, repregunta y califica lo que dijo, no lo que esperabas oír.",
    "reglas_evaluador": [
        {"i": "🤫", "t": "Calla 10 segundos", "d": "Después de cada pregunta espera. El silencio hace que el estudiante piense en voz alta. No rellenes tú."},
        {"i": "❓", "t": "Pregunta abierta primero", "d": "Empieza por “cuéntame cómo…”, “¿por qué…?”, “¿qué cambiarías si…?”. Las preguntas cerradas solo sirven para confirmar un dato."},
        {"i": "🔍", "t": "Pide un ejemplo con sus números", "d": "Quien entendió puede decir qué midió, cuánto costó y qué le sorprendió. Quien memorizó, recita definiciones."},
        {"i": "🪜", "t": "Sube y baja de profundidad", "d": "Usa las repreguntas de cada pregunta: si responde bien, súbele un nivel; si se traba, baja a un ejemplo concreto."},
        {"i": "🔀", "t": "Premia las alternativas", "d": "No hay una solución única. Una respuesta distinta a la tuya, bien justificada, vale lo mismo o más."},
        {"i": "🧾", "t": "Anota citas, no impresiones", "d": "En el campo de evidencia escribe lo que dijo. Así la nota es defendible y la retroalimentación, concreta."},
        {"i": "🙅", "t": "No regales la respuesta", "d": "Si se traba, haz otra pregunta que lo acerque. Si aun así no llega, queda registrado como nivel 1 o 2: eso también es información."},
    ],
    "flujo": [
        "**Antes**: el estudiante te da acceso a su repositorio (README, ADR, `docs/` y evidencias). Revisa la checklist del pipeline en el paquete de la misión (15–20 min). Su ficha de trade-offs vive en su navegador: pídele que la tenga abierta en la reunión.",
        "**Oficina o revisión de diseño** (opcional, 15 min): una conversación intermedia sobre una decisión o un concepto.",
        "**Oral de cierre** (20 min): demo corta con su ficha de trade-offs abierta en pantalla, preguntas específicas de la misión, 2–3 preguntas generales del banco y una carta de restricción.",
        "**Después**: califica pipeline y comprensión, escribe retroalimentación y exporta los resultados para que el estudiante los importe.",
    ],
    "rubrica": {
        "puntos": {1: 2, 2: 5, 3: 8, 4: 10},
        "escala": [
            {"t": "Reconoce", "d": "Repite términos o pasos sin poder explicarlos con otras palabras. Depende de las pistas."},
            {"t": "Explica", "d": "Explica lo que hizo con sus palabras, pero con huecos o errores. No compara alternativas con rigor."},
            {"t": "Aplica y justifica", "d": "Explica con claridad, elige entre alternativas y justifica con números propios. Es el nivel de un mid-level."},
            {"t": "Evalúa y transfiere", "d": "Adapta la solución a un contexto nuevo, detecta límites y riesgos sin ayuda y propone mejoras con criterio."},
        ],
        "criterios": [
            {"id": "tec", "nombre": "Precisión técnica", "guia": "¿Lo que dice es correcto y está bien nombrado (términos en inglés, conceptos exactos)?",
             "niveles": {1: "Confunde conceptos o usa términos sin saber qué significan.", 2: "Correcto en lo básico; errores o vaguedad en detalles que importan.", 3: "Correcto y preciso. Usa los términos adecuados y explica el porqué de cada pieza.", 4: "Preciso incluso en casos borde; corrige un detalle propio o ajeno sin que se lo pidan."}},
            {"id": "alt", "nombre": "Alternativas y trade-offs", "guia": "¿Compara caminos y sabe cuándo elegiría cada uno?",
             "niveles": {1: "Solo conoce la solución que implementó.", 2: "Menciona otra opción pero no sabe compararlas.", 3: "Compara al menos dos alternativas con ventajas, costos y condiciones de cambio.", 4: "Compara con datos propios, anticipa cuándo cambiaría de decisión y qué señal lo avisaría."}},
            {"id": "costo", "nombre": "Costo y escala", "guia": "¿Sabe qué cuesta, qué crece y qué se rompería con 100× datos?",
             "niveles": {1: "No sabe qué parte cuesta o escala.", 2: "Sabe qué servicios cuestan pero no cuánto ni por qué.", 3: "Estima costos con sus mediciones y explica qué palancas los reducen.", 4: "Razona el escenario big data: qué cambia, qué no, y qué no vale la pena sobre-ingeniar."}},
            {"id": "fallas", "nombre": "Fallas y operación", "guia": "¿Piensa en reintentos, duplicados, datos malos y qué hacer a las 3 a.m.?",
             "niveles": {1: "Asume que todo sale bien.", 2: "Nombra fallas posibles pero sin plan.", 3: "Diseñó para fallas: idempotencia, validaciones y una forma de enterarse y recuperar.", 4: "Prioriza riesgos, define alertas y un runbook y explica qué falla es la más peligrosa y por qué."}},
            {"id": "com", "nombre": "Comunicación", "guia": "¿Se explica claro, con estructura y adaptándose a quien escucha?",
             "niveles": {1: "Respuestas desordenadas o solo recita.", 2: "Se entiende, pero sin estructura ni ejemplos.", 3: "Estructura clara (contexto → decisión → resultado), con un ejemplo concreto.", 4: "Adapta la explicación a quien pregunta (técnico, finanzas, negocio) y es breve sin perder precisión."}},
        ],
    },
    "politica": """**Nota total = 50 % pipeline + 50 % comprensión.**

- **Pipeline (50 pts):** una checklist por misión. Cada punto indica cómo verificarlo y qué banderas rojas buscar. Se califica con evidencia en el repo, en la consola o corriendo el código.
- **Comprensión (50 pts):** 5 criterios, cada uno de nivel 1 a 4 (valen 2, 5, 8 y 10 puntos). Se califica con lo que el estudiante dice en la reunión.

**Se aprueba con ≥ 70 puntos _y_ todos los conceptos núcleo de la misión en nivel 3 o 4.** Los conceptos núcleo dan las insignias de la misión.

**Segunda oportunidad.** Si un concepto núcleo queda en nivel 1 o 2, dale 15 minutos de repaso y vuelve a preguntar **con una carta distinta** en la misma sesión o dentro de la semana. Quien tropieza y se corrige rápido también está aprendiendo.

**Integridad.** El estudiante puede usar IA para aprender y revisar. Lo que importa es que pueda explicar, modificar y defender su solución sin ayuda. Revisa su historial de Git: commits graduales y mensajes con sentido son buena señal; un único commit gigante, no.

**Calibración.** En la Temporada 1 es normal ver niveles 2–3. Al terminar la Temporada 5 el objetivo es nivel 3 sólido en todo y nivel 4 en varios conceptos: eso es mid-level.""",
    "reuniones": [
        {"id": "oficina", "nombre": "Oficina (teach-back)", "min": 15, "cuando": "A mitad de una misión o después de un bloque difícil. Informal: el estudiante explica y tú preguntas.",
         "agenda": [{"min": 3, "t": "Contexto: **¿en qué estás y qué te tiene atascado?**"}, {"min": 8, "t": "Teach-back: **“explícamelo como si fuera un colega nuevo”**"}, {"min": 4, "t": "Repreguntas y siguiente paso"}],
         "guion": """**Frases que funcionan:** “Cuéntame con tus palabras qué hace esto”, “¿Qué pasaría si lo corro dos veces?”, “¿Qué alternativa descartaste y por qué?”.

**Qué evitar:** corregir de inmediato. Primero deja que termine; luego señala una cosa a la vez."""},
        {"id": "diseno", "nombre": "Revisión de diseño", "min": 15, "cuando": "Antes de construir lo grande (misiones de diseño, jefes) o en el punto de decisión.",
         "agenda": [{"min": 3, "t": "Pitch del diseño con diagrama"}, {"min": 7, "t": "Alternativas y trade-offs: **¿qué otra cosa pudiste hacer?**"}, {"min": 5, "t": "Carta de restricción: cambia una variable y observa cómo rediseña"}],
         "guion": """**Objetivo:** que el estudiante defienda decisiones, no que adivine tu diseño.

Tras el pitch pregunta: “¿Cuál es la parte más frágil?” y “¿Qué mediste para elegir esto?”. Cierra con una carta de restricción."""},
        {"id": "cierre", "nombre": "Oral de cierre", "min": 20, "cuando": "Al terminar cada misión, con el teardown ya hecho.",
         "agenda": [{"min": 3, "t": "Demo: pipeline corriendo y repositorio"}, {"min": 7, "t": "Preguntas específicas de la misión"}, {"min": 5, "t": "Preguntas generales del banco (2–3)"}, {"min": 3, "t": "Carta de restricción o de transferencia"}, {"min": 2, "t": "Retro: **qué haría distinto**"}],
         "guion": """**Orden recomendado:** una pregunta específica en abierto → repreguntas → una general de otra área → una carta final.

Pide **una** pregunta en inglés al final (modo entrevista). No penalices el acento ni la gramática: evalúa si entiende y transmite la idea.

Al terminar, califica en el paquete de la misión mientras tienes frescas las citas."""},
        {"id": "vivo", "nombre": "SQL / Python en vivo (sin IA)", "min": 20, "cuando": "Una vez por temporada, para comprobar fluidez real.",
         "agenda": [{"min": 3, "t": "Se comparte pantalla y se explica el dataset"}, {"min": 12, "t": "2 ejercicios (SQL y Python) pensando en voz alta"}, {"min": 5, "t": "Revisión: **¿cómo lo probarías? ¿qué casos borde?**"}],
         "guion": """Que **piense en voz alta**. No evalúes la sintaxis perfecta: evalúa cómo descompone el problema, cómo valida resultados y cómo reacciona a un error.

Ejercicios típicos: top-N por grupo con *window functions*, deduplicar por llave, *join* que multiplica filas, parsear un archivo con filas rotas."""},
        {"id": "examen", "nombre": "Examen de temporada", "min": 60, "cuando": "Al cerrar cada temporada. Integra todo lo visto.", "agenda": [{"min": 20, "t": "Diseño en pizarra de un caso nuevo"}, {"min": 20, "t": "SQL/Python en vivo (sin IA)"}, {"min": 10, "t": "Incidente: diagnóstico guiado"}, {"min": 10, "t": "Entrevista cruzada (en inglés)"}],
         "guion": """Consulta la sección **Exámenes de temporada**. Califica con la misma rúbrica de 5 criterios."""},
    ],
    "cartas": [
        {"t": "💸 Presupuesto ÷ 10", "d": "El cliente quiere el mismo resultado por la décima parte del costo. ¿Qué cambias primero y cómo sabrías que funcionó?", "buscar": "Medir antes de cambiar; palancas concretas (formato columnar, poda de particiones, cómputo más pequeño, apagado, ciclo de vida); no sacrificar calidad en silencio."},
        {"t": "📈 Volumen ×100", "d": "Los datos crecen 100 veces. ¿Qué se rompe primero y qué dejarías igual?", "buscar": "Cuello de botella concreto (archivos pequeños, cómputo, consultas), cambio de motor justificado, y **no** sobre-ingeniar antes de que haga falta."},
        {"t": "⚡ Casi en tiempo real", "d": "Ahora necesitan el dato con menos de un minuto de retraso. ¿Qué cambia en tu diseño?", "buscar": "Preguntar si de verdad se necesita; diferencia entre micro-batch y streaming; estado, orden, duplicados y costo continuo."},
        {"t": "🔁 Reproceso de hace tres meses", "d": "Descubren un error en una regla de limpieza de hace 3 meses. ¿Cómo reprocesas sin duplicar ni romper dashboards?", "buscar": "Idempotencia, reproceso por partición o MERGE, versionado/time travel, comunicación a consumidores."},
        {"t": "🧬 Cambio de esquema sin aviso", "d": "El proveedor añade una columna y cambia el tipo de otra. Tu pipeline falla (o peor: no falla). ¿Qué haces?", "buscar": "Detección, cuarentena, evolución de esquema controlada, contratos de datos y conversación con el proveedor."},
        {"t": "🕵️ Aparece PII", "d": "Descubres que una columna contiene correos y teléfonos y nadie lo sabía. ¿Qué haces hoy y qué cambias a futuro?", "buscar": "Clasificar, restringir acceso, enmascarar/seudonimizar, minimizar, borrado bajo solicitud y quién decide."},
        {"t": "🌙 Falla a las 3 a.m.", "d": "Una alarma suena de madrugada. ¿Qué miras primero? ¿Qué debería estar escrito de antemano?", "buscar": "Runbook, métricas, logs, alcance del daño, rollback, postmortem sin culpas."},
        {"t": "👥 Tres equipos más", "d": "Tres equipos nuevos quieren consumir tu tabla. ¿Qué preparas antes de abrirles acceso?", "buscar": "Contrato de datos, documentación, catálogo, permisos por rol, SLAs, versionado, comunicación de cambios."},
        {"t": "🔀 Cambio de motor", "d": "Te piden mover esto de Athena a Snowflake (o a Databricks). ¿Qué se conserva y qué se rehace?", "buscar": "Separar datos, lógica y orquestación; formatos abiertos; qué es portable (SQL, Parquet/Iceberg) y qué no."},
        {"t": "🧪 Los números no cuadran", "d": "Finanzas dice que los ingresos de marzo son distintos a los de tu tabla. ¿Cómo investigas?", "buscar": "Reconciliación paso a paso (conteos y sumas por capa), definiciones distintas, duplicados, zonas horarias, filtros."},
        {"t": "🌍 Cae una región", "d": "Una región de nube cae durante 6 horas. RPO de 1 hora, RTO de 4 horas. ¿Qué tienes y qué te falta?", "buscar": "Replicación, backups, qué datos son reconstruibles, costo de la redundancia y simulacros."},
        {"t": "🪙 Se acabaron los créditos", "d": "Los créditos gratuitos terminaron. ¿Qué dejas encendido, qué apagas y qué rediseñas?", "buscar": "Prioriza por valor/costo, apagado automático, cambios de motor, almacenamiento en frío, presupuestos y alertas."},
        {"t": "🧓 Heredas un pipeline", "d": "Heredas un pipeline sin documentación que “casi siempre funciona”. Tu primera semana, ¿qué haces?", "buscar": "Entender antes de cambiar: lineage, pruebas de humo, observabilidad, runbook; refactor incremental con red de seguridad."},
    ],
    "examenes": {
        "intro": """Al cerrar cada temporada hay un **examen integrador de ~60 minutos**. No mide memoria: mide si el estudiante puede resolver algo **nuevo** con lo que ya practicó.

Se califica con la misma rúbrica de 5 criterios. La temporada se aprueba con promedio ≥ 70 y ningún criterio en nivel 1.""",
        "partes": [
            {"t": "Diseño en pizarra", "min": 20, "d": "Un caso nuevo con requisitos ambiguos. El estudiante pregunta, dibuja y defiende. Tú cambias una variable con una carta de restricción."},
            {"t": "SQL y Python en vivo", "min": 20, "d": "Dos ejercicios sin IA con un dataset pequeño, pensando en voz alta. Se evalúa descomposición, validación y manejo de errores."},
            {"t": "Incidente guiado", "min": 10, "d": "Un dashboard con números raros o un job fallido. Debe diagnosticar con los datos que pida y proponer arreglo y prevención."},
            {"t": "Entrevista cruzada", "min": 10, "d": "3–4 preguntas del banco, **en inglés**, de áreas distintas. Se evalúa claridad y precisión, no acento."},
        ],
        "nota": "_Los casos y rúbricas específicos de cada examen se generan junto con la temporada correspondiente. Esta estructura ya está lista._",
    },
}
