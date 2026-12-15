# -*- coding: utf-8 -*-
"""Misión 00 · Sala de máquinas (preparación del entorno).

Convención: cada bloque `code`, `consola`, `tarea`+`code` y cada ítem de teardown con código declara
"donde" (ver LUGARES en programa.py). `consola` = pasos con clics en una web; los comandos van en bloques `code`.
"""

GITIGNORE = r'''# entornos y cachés
.venv/
__pycache__/
*.pyc
.ipynb_checkpoints/
.DS_Store

# datos: JAMÁS al repositorio (se descargan desde su fuente; la guía dice de dónde)
data/
datos/
*.csv
*.tsv
*.xlsx
*.xls
*.parquet
*.avro
*.orc
*.ndjson
*.jsonl
*.gz
*.zip
*.db
*.sqlite
*.duckdb

# secretos: JAMÁS al repositorio
.env
.env.*
!.env.example
.aws/
*.pem
*.key
'''

BREW = r'''/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
'''

INSTALAR_MAC = r'''brew install git uv jq awscli gh
brew install --cask visual-studio-code
'''

INSTALAR_WIN = r'''winget install --id Git.Git -e
winget install --id astral-sh.uv -e
winget install --id jqlang.jq -e
winget install --id Amazon.AWSCLI -e
winget install --id GitHub.cli -e
winget install --id Microsoft.VisualStudioCode -e
'''

VERSIONES = r'''git --version
uv --version
jq --version
aws --version
gh --version
'''

REPO_BASE = r'''mkdir -p ~/de-lab && cd ~/de-lab
git init -b main
git config --global user.name "Tu Nombre"
git config --global user.email "ID+usuario@users.noreply.github.com"   # tu correo privado de GitHub
printf '# DE Lab\n\nMis misiones de Data Engineering.\n' > README.md
'''

PRIMER_COMMIT = r'''git add .gitignore README.md
git status                # ¿solo esos dos archivos?
git commit -m "Inicializa el repositorio con .gitignore"
git remote add origin https://github.com/TU_USUARIO/de-lab.git
git push -u origin main
'''

ARRANQUE = r'''cd ~/de-lab                       # tu carpeta de trabajo
aws sso login --profile admin     # se abre el navegador; confirma
export AWS_PROFILE=admin          # esta terminal usará el perfil admin
aws sts get-caller-identity       # debe mostrar tu cuenta; si falla, repite el login
'''

AWS_CONFIG = r'''[profile admin]
sso_session = delab
sso_account_id = 123456789012
sso_role_name = AdministratorAccess
region = us-east-1
output = json

[sso-session delab]
sso_start_url = https://d-xxxxxxxxxx.awsapps.com/start
sso_region = us-east-1
sso_registration_scopes = sso:account:access
'''

PRUEBA_SESION = r'''aws sts get-caller-identity --profile admin
export AWS_PROFILE=admin        # variable de entorno: evita repetir --profile (solo en esta terminal)
aws sts get-caller-identity
'''

SUBIR_HOLA = r'''mkdir -p data
printf 'hola desde la Sala\n' > data/hola.txt
aws s3 cp data/hola.txt s3://TU-BUCKET-DE-PRUEBA/hola.txt
'''

PISTAS_RETO = r'''# curl -fSL -o data/taxi_zone_lookup.csv URL
# wc -l ...   head -n 3 ...
# aws s3 cp ... s3://TU-BUCKET-DE-PRUEBA/...
# aws s3api head-object --bucket ... --key ...
'''

TEARDOWN_SALA = r'''# 1) Simula primero: no borra nada
aws s3 rm s3://TU-BUCKET-DE-PRUEBA --recursive --dryrun
# 2) Borra de verdad: primero el contenido, luego el bucket
aws s3 rm s3://TU-BUCKET-DE-PRUEBA --recursive
aws s3 rb s3://TU-BUCKET-DE-PRUEBA
# 3) Comprueba: ya no debe aparecer
aws s3 ls
'''

DBX_TESTS = r'''# Prueba 1 · ¿dónde estoy?
display(spark.sql("SELECT current_catalog() AS catalogo, current_schema() AS esquema, current_user() AS usuario"))

# Prueba 2 · ¿qué dominios públicos puedo alcanzar? (solo abre la conexión, no descarga)
import urllib.request
URLS = {
    "tlc (CloudFront)": "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv",
    "gharchive": "https://data.gharchive.org/2024-01-15-12.json.gz",
    "open-meteo": "https://archive-api.open-meteo.com/v1/archive?latitude=40.71&longitude=-74.0&start_date=2024-01-01&end_date=2024-01-02&hourly=temperature_2m",
}
for nombre, url in URLS.items():
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "delab-learning/1.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            print("OK    ", nombre, r.status)
    except Exception as e:
        print("FALLA ", nombre, type(e).__name__, str(e)[:90])

# Prueba 3 · Volume: crear, escribir y leer
spark.sql("CREATE VOLUME IF NOT EXISTS aterrizaje")
cat = spark.sql("SELECT current_catalog()").first()[0]
sch = spark.sql("SELECT current_schema()").first()[0]
ruta = f"/Volumes/{cat}/{sch}/aterrizaje/hola.txt"
dbutils.fs.put(ruta, "hola desde la Sala de máquinas", True)
display(spark.read.text(ruta))
'''

DBX_S3 = r'''# Prueba 4 · leer tu bucket de prueba de S3 (haz esto después de la misión "Calentamiento")
# Anota el mensaje EXACTO que obtengas: es información valiosa, no un fracaso.
try:
    display(spark.read.text("s3://TU-BUCKET-DE-PRUEBA/hola.txt"))
except Exception as e:
    print(type(e).__name__)
    print(str(e)[:600])
'''

PROYECTO = {
    "id": "sala",
    "estudiante": {
        "meta": {
            "verificado": "2026-12-14",
            "versiones": [
                ["AWS CLI", "v2 (`aws --version` debe mostrar 2.x)"],
                ["Python / uv", "uv 0.9 o superior; Python 3.11+"],
                ["Git", "2.40 o superior"],
                ["Terminal", "macOS: Terminal o la de VS Code. Windows: Git Bash dentro de VS Code"],
                ["Navegador", "Cualquiera moderno"],
                ["Región AWS", "us-east-1 (N. Virginia) para todo el programa"],
            ],
        },
        "ticket": {
            "de": "Equipo DE Lab · Operaciones",
            "texto": """Bienvenida/o. Antes de construir pipelines necesitas **dónde** construirlos y **cómo** no quemar dinero ni filtrar llaves.

La Sala tiene cuatro partes, en este orden: **1)** tu terminal, GitHub y Git; **2)** AWS seguro (cuenta, presupuesto, SSO y CLI); **3)** Databricks y Snowflake; **4)** un calentamiento con S3 y tu primer teardown. Son unas 3–4 horas, repartibles en dos días.

Y haz algo que casi nadie hace: **comprueba qué puede y qué no puede** cada plataforma desde tu plan antes de depender de ella.""",
        },
        "aprender": [
            "Distinguir **dónde** se escribe cada cosa: tu terminal, la consola web de AWS o un editor SQL",
            "Entrar a AWS **sin llaves estáticas** (IAM Identity Center: SSO con credenciales temporales)",
            "Poner **alertas de costo** (AWS Budgets) antes de crear el primer recurso",
            "Qué ofrece, qué limita y cuánto dura cada plataforma gratuita",
            "Un repositorio limpio: `.gitignore` y un primer commit, para **nunca** subir secretos ni datos",
        ],
        "practicar": [
            "Leer mensajes de error y anotarlos con exactitud",
            "Comandos básicos de terminal, Git y AWS CLI (perfiles y variables de entorno)",
            "Decidir con evidencia (pruebas de conectividad) y no con suposiciones",
        ],
        "radar": ["IAM", "MFA", "Least privilege", "FinOps", "IAM Identity Center", "AWS CLI profile", "Environment variable", "AWS Budgets", ".gitignore", "Commit"],
        "arquitectura": {
            "title": "Tu escritorio de trabajo",
            "nodes": [
                {"id": "pc", "label": "Tu laptop", "sub": "VS Code · uv · git · CLI", "kind": "proc", "col": 0, "row": 1},
                {"id": "gh", "label": "GitHub", "sub": "repo privado + 2FA", "kind": "src", "col": 0, "row": 2},
                {"id": "sso", "label": "IAM Identity Center", "sub": "SSO + MFA", "kind": "sec", "col": 1, "row": 0},
                {"id": "aws", "label": "Cuenta AWS", "sub": "S3 de prueba", "kind": "store", "col": 2, "row": 0},
                {"id": "bud", "label": "Budgets", "sub": "alertas de costo", "kind": "ops", "col": 3, "row": 0},
                {"id": "snow", "label": "Snowflake", "sub": "se activa en la Misión 02", "kind": "serve", "col": 2, "row": 1},
                {"id": "dbx", "label": "Databricks Free", "sub": "pruebas de conectividad", "kind": "serve", "col": 2, "row": 2},
            ],
            "edges": [["pc", "sso", "login"], ["sso", "aws"], ["aws", "bud", "alertas"], ["pc", "snow"], ["pc", "dbx"], ["pc", "gh", "git push"]],
        },
        "datos": [
            {"nombre": "Archivo de práctica", "url": "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv", "nota": "El catálogo de zonas de taxis de NYC (12 KB). Lo usarás para el calentamiento con la terminal y S3. Se descarga a `data/` (que tu `.gitignore` ignora)."},
        ],
        "preguntate": [
            "¿Por qué una cuenta en la nube **pide tarjeta** aunque tengas créditos gratis? ¿Qué te protege de una sorpresa?",
            "¿Qué es peor: una llave que se filtra y **nunca caduca**, o una credencial que dura 8 horas? ¿Por qué?",
            "Si una plataforma gratuita **bloquea** algo (por ejemplo, salir a internet), ¿cómo lo descubres antes de planear un proyecto sobre ella?",
            "¿Qué información de tu cuenta nunca deberías pegar en un chat, un issue o un commit?",
        ],
        "misiones": [
            # ------------------------------------------------------------------ escritorio
            {"id": "terminal", "fase": "1 · Tu escritorio", "titulo": "Tu terminal y tus herramientas", "tiempo": "40 min", "bloques": [
                {"t": "txt", "md": """Una **terminal** es una ventana donde escribes comandos, y cada comando se ejecuta **en el computador donde está esa terminal**. En este programa usas **solo la de tu computador** (💻 *Tu terminal*). AWS ofrece otra dentro de su web (*CloudShell*): **no la usamos**.

Cada bloque de código y cada lista de pasos lleva una **etiqueta de color** que dice dónde va. Mírala antes de copiar."""},
                {"t": "enlaces", "items": [["#/empezar", "📋 Antes de empezar: dónde va cada cosa"], ["#/cli", "⌨️ CLI básico"]]},
                {"t": "nota", "titulo": "🍎 macOS", "md": "Abre la app **Terminal** (Spotlight → *Terminal*). Primero comprueba si tienes Homebrew, el gestor de programas de macOS."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "¿Tienes Homebrew?", "code": "brew --version"},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Solo si dio «command not found»: instala Homebrew", "code": BREW},
                {"t": "txt", "md": "Al terminar, el instalador muestra unos comandos bajo **Next steps**: ejecútalos tal cual y abre una terminal nueva."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Instala las herramientas (macOS)", "code": INSTALAR_MAC},
                {"t": "nota", "titulo": "🪟 Windows", "md": "Abre **PowerShell** desde el menú Inicio y pega las líneas **una por una**. Si `winget` no existe, instala *App Installer* desde Microsoft Store."},
                {"t": "code", "lang": "powershell", "donde": "powershell", "titulo": "Instala las herramientas (Windows)", "code": INSTALAR_WIN},
                {"t": "nota", "titulo": "Después de instalar (Windows)", "md": "Cierra y abre VS Code. Con `Ctrl+Shift+P` busca **Terminal: Select Default Profile** y elige **Git Bash**. Desde ahora **todo** el programa se hace en Git Bash; PowerShell no se vuelve a usar. Si un asistente interactivo se queda en blanco, ejecútalo en la terminal **integrada de VS Code**, no en la ventana suelta de Git Bash."},
                {"t": "tarea", "md": "En VS Code abre una terminal (**Terminal → New Terminal**) y pega estas líneas. Cada una debe mostrar un número de versión.", "lang": "bash", "donde": "local", "titulo": "Comprobar la instalación", "code": VERSIONES},
                {"t": "check", "md": "Las cinco líneas muestran versión y ninguna dice *command not found*. `aws --version` empieza por **aws-cli/2**."},
                {"t": "ask", "md": "Si pegas un comando en la terminal equivocada (por ejemplo, la de AWS en vez de la tuya), ¿qué cambia? ¿Cómo sabes **en qué computador y en qué carpeta** estás?"},
            ]},
            {"id": "github", "fase": "1 · Tu escritorio", "titulo": "GitHub: tu cuenta, 2FA y repositorio privado", "tiempo": "20 min", "bloques": [
                {"t": "txt", "md": "GitHub guarda tu código en la nube y te deja compartirlo con tu evaluador. Aquí solo creas la cuenta y un repositorio **vacío**; el contenido lo subes en el siguiente paso."},
                {"t": "consola", "donde": "github", "titulo": "Cuenta, 2FA y repositorio", "pasos": [
                    "Crea tu cuenta en **github.com** y activa la verificación en dos pasos (*Settings → Password and authentication → Two-factor authentication*).",
                    "En *Settings → Emails* activa **Keep my email addresses private** y copia tu correo privado: `ID+usuario@users.noreply.github.com`. Lo usarás en el próximo paso.",
                    "**New repository**: nombre `de-lab`, **Private**, **sin** README ni .gitignore (ya los tendrás en tu computador).",
                ]},
                {"t": "txt", "md": "Ahora conecta **tu terminal** con tu cuenta. Elige **GitHub.com**, protocolo **HTTPS**, acepta autenticar Git y elige **Login with a web browser**. Copia el código de 8 caracteres que muestra y pégalo en la página que se abre. No se guarda ninguna llave en tus archivos."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Iniciar sesión en GitHub desde la terminal", "code": "gh auth login\ngh auth status"},
                {"t": "check", "md": "`gh auth status` dice *Logged in to github.com* y ves tu repositorio `de-lab` vacío en la web."},
            ]},
            {"id": "git", "fase": "1 · Tu escritorio", "titulo": "Tu carpeta de trabajo, .gitignore y primer push", "tiempo": "25 min", "bloques": [
                {"t": "txt", "md": "Un [[Commit]] es una foto del proyecto con un mensaje que explica **por qué** cambió. El [[.gitignore]] decide qué archivos **nunca** entran en esas fotos: por eso se crea **antes** del primer commit y vuelve imposible subir por accidente datos o secretos."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Tu carpeta de trabajo y tu identidad en Git", "code": REPO_BASE},
                {"t": "nota", "titulo": "Abre la carpeta en VS Code", "md": "**File → Open Folder** → `de-lab`. Desde ahora trabajas dentro de esta carpeta y abres la terminal de VS Code estando en ella."},
                {"t": "tarea", "md": "Crea el archivo **`.gitignore`** en la raíz de `de-lab` (en VS Code: *New File*) con este contenido, **antes** del primer commit. No se pega en ninguna terminal.", "lang": "text", "donde": "archivo", "titulo": ".gitignore", "code": GITIGNORE},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Primer commit y primer push", "code": PRIMER_COMMIT},
                {"t": "consola", "donde": "github", "titulo": "Invitar a tu evaluador", "pasos": [
                    "En tu repositorio de GitHub: **Settings → Collaborators → Add people** y escribe el usuario de tu evaluador.",
                ]},
                {"t": "warn", "md": "Si algún día subes una llave por error, **borrarla en un commit nuevo no basta**: queda en el historial. Hay que **revocarla** primero. Lo practicarás en la Misión 18."},
                {"t": "check", "md": "`git log --oneline` muestra tu primer commit, `git status` dice *nothing to commit, working tree clean*, y en GitHub ves tus archivos y a tu evaluador como colaborador."},
            ]},
            # ------------------------------------------------------------------ AWS
            {"id": "aws-cuenta", "fase": "2 · AWS seguro", "titulo": "Crea tu cuenta de AWS y protege la cuenta raíz", "tiempo": "30 min", "bloques": [
                {"t": "txt", "md": """La **cuenta raíz** (*root user*) es el dueño absoluto de la cuenta. Sirve para crearla y para tareas de facturación, y **nada más**. Todo lo demás se hace con un usuario de IAM Identity Center con permisos limitados."""},
                {"t": "consola", "donde": "aws", "titulo": "Crear la cuenta", "pasos": [
                    "Entra a **aws.amazon.com** y pulsa **Create an AWS Account**.",
                    "Usa un correo que controles y un nombre de cuenta como `delab-sandbox`. Verifica el correo con el código que te llega.",
                    "Crea una contraseña larga y única para la cuenta raíz (guárdala en un gestor de contraseñas).",
                    "Elige el plan: **Paid plan** (mira la página *Costos y teardown* en la barra lateral para entender por qué lo recomendamos).",
                    "Añade un método de pago, verifica tu teléfono y elige el soporte **Basic** (gratis).",
                ]},
                {"t": "cost", "md": "**Cómo se mantiene barato:** un presupuesto con aviso (el siguiente paso), una sola región (`us-east-1`), datos pequeños y **borrar lo que creas** al terminar cada misión. Lo que cobra es lo que se queda encendido."},
                {"t": "consola", "donde": "aws", "titulo": "Proteger la cuenta raíz con MFA", "pasos": [
                    "Inicia sesión como **Root user** y abre el menú con tu nombre de cuenta (arriba a la derecha) → **Security credentials**.",
                    "En **Multi-factor authentication (MFA)** pulsa **Assign MFA device** y registra una app autenticadora o una llave de seguridad/passkey.",
                    "En la misma página, en **Access keys**, comprueba que **no hay ninguna** llave de la cuenta raíz. Si existe alguna, elimínala.",
                ]},
                {"t": "warn", "md": "**Nunca** crees access keys para la cuenta raíz. En este programa no existe ningún caso en el que las necesites."},
                {"t": "check", "md": "En *Security credentials* aparece un dispositivo MFA asignado y **0 access keys**."},
                {"t": "ask", "md": "¿Por qué se recomienda no usar la cuenta raíz para el trabajo diario? ¿Qué podría hacer alguien que consiga sus credenciales?"},
            ]},
            {"id": "aws-budget", "fase": "2 · AWS seguro", "titulo": "Alertas de costo antes de crear nada", "tiempo": "15 min", "bloques": [
                {"t": "txt", "md": "Un presupuesto de [[AWS Budgets]] **avisa**, no frena. Aun así es tu primera línea de defensa: si algo se queda encendido, te enteras en horas y no a fin de mes."},
                {"t": "consola", "donde": "aws", "titulo": "Presupuesto mensual", "pasos": [
                    "Busca **Billing and Cost Management** → **Budgets** → **Create budget**.",
                    "Elige **Use a template (simplified)** → **Monthly cost budget**.",
                    "Nombre `delab-mensual`, monto `10` (USD) y tu correo en *Email recipients*. **Create budget**.",
                    "En **Billing preferences** activa las alertas de uso de capa gratuita (*Free Tier alerts*) hacia tu correo.",
                    "Abre **Credits** y anota **cuántos créditos tienes y cuándo vencen**.",
                ]},
                {"t": "cost", "md": "La plantilla simplificada avisa cuando te acercas o superas el monto, o cuando el pronóstico lo supera. **No detiene nada**. Más adelante verás límites que sí frenan (Athena, Snowflake)."},
                {"t": "check", "md": "En *Budgets* aparece `delab-mensual` con tu correo configurado y sin alertas activas."},
                {"t": "ask", "md": "Si un presupuesto solo avisa, ¿qué mecanismos **sí frenan** el gasto en una plataforma de datos? Anota dos ideas; en las misiones las verás reales."},
            ]},
            {"id": "aws-sso", "fase": "2 · AWS seguro", "titulo": "IAM Identity Center: tu usuario sin llaves", "tiempo": "30 min", "bloques": [
                {"t": "txt", "md": """[[IAM Identity Center]] te da **inicio de sesión único (SSO)** con credenciales **temporales**: en vez de una llave de [[IAM]] que vale para siempre, tu terminal recibe una sesión que caduca sola. Es el estándar moderno y evita la causa más común de filtraciones: llaves olvidadas en el código."""},
                {"t": "consola", "donde": "aws", "titulo": "Habilitar y crear tu usuario", "pasos": [
                    "Inicia sesión con el usuario raíz (es la última vez en esta sala) y elige la región **us-east-1** arriba a la derecha. Será tu región de trabajo.",
                    "Busca **IAM Identity Center** → **Enable**. Si la consola te ofrece elegir el tipo de instancia, escoge la **instancia de organización** (con AWS Organizations): la de “solo esta cuenta” no sirve para dar acceso a cuentas de AWS. Los nombres exactos pueden variar.",
                    "En **Users** → **Add user** escribe tu correo, nombre y apellido. AWS te enviará una invitación.",
                    "En **Permission sets** → **Create permission set** → *Predefined* → **AdministratorAccess**. En *Session duration* elige **8 horas**.",
                    "En **AWS accounts** marca tu cuenta → **Assign users or groups** → tu usuario → el permission set → **Submit**.",
                    "Abre la invitación en tu correo, define la contraseña y **registra MFA** (app autenticadora o passkey).",
                    "En el *Dashboard* de Identity Center copia el **AWS access portal URL** (algo como `https://d-xxxxxxxxxx.awsapps.com/start`).",
                    "Cierra la sesión raíz. Desde ahora entras por el portal.",
                ]},
                {"t": "warn", "md": "La región de IAM Identity Center **no se puede cambiar** sin deshabilitarlo y perder la configuración. Elige bien al habilitarlo."},
                {"t": "cost", "md": "Identity Center no cuesta. Habilitarlo crea una *organización* de AWS: por eso el **Paid plan** es la opción coherente con este programa."},
                {"t": "check", "md": "Entras al portal con tu usuario y MFA, y ves tu cuenta con el rol **AdministratorAccess**."},
                {"t": "ask", "md": "Si una llave permanente y una credencial de 8 horas se filtran, ¿qué diferencia hay en el daño posible? ¿Qué más cambia en el día a día?"},
            ]},
            {"id": "aws-cli", "fase": "2 · AWS seguro", "titulo": "Conecta tu terminal con AWS (CLI v2 + SSO)", "tiempo": "20 min", "bloques": [
                {"t": "txt", "md": "Un **profile** ([[AWS CLI profile]]) es una configuración con nombre: a qué cuenta, rol y región apunta la CLI. Para no repetir `--profile` en cada comando, lo fijas con una [[Environment variable|variable de entorno]]: `AWS_PROFILE`. Estos comandos se escriben en **tu terminal** (💻), no en la consola web de AWS."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Configurar el acceso (una sola vez)", "code": "aws configure sso"},
                {"t": "tabla", "cols": ["Lo que te pregunta", "Qué respondes"], "filas": [
                    ["`SSO session name`", "`delab`"],
                    ["`SSO start URL`", "La URL del portal que copiaste (`https://d-xxxxxxxxxx.awsapps.com/start`)"],
                    ["`SSO region`", "`us-east-1`"],
                    ["`SSO registration scopes`", "Enter: deja el valor por defecto"],
                    ["Se abre el navegador", "Autoriza el acceso con tu usuario y MFA; vuelve a la terminal"],
                    ["Cuenta y rol", "Elige tu cuenta y el rol `AdministratorAccess`"],
                    ["`CLI default client Region`", "`us-east-1`"],
                    ["`CLI default output format`", "`json`"],
                    ["`Profile name`", "`admin`"],
                ]},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Probar la sesión", "code": PRUEBA_SESION},
                {"t": "nota", "titulo": "Así queda tu configuración", "md": "Se guarda en el archivo `~/.aws/config` (ábrelo y mira). **No hay llaves**: solo un nombre de sesión SSO y la URL del portal."},
                {"t": "code", "lang": "ini", "donde": "archivo", "titulo": "~/.aws/config (ejemplo)", "code": AWS_CONFIG},
                {"t": "check", "md": "El comando devuelve un JSON con `Account` y un `Arn` que contiene `assumed-role/AWSReservedSSO_AdministratorAccess`. Además, `ls ~/.aws` **no** muestra un archivo `credentials`."},
                {"t": "nota", "titulo": "Cuando caduque la sesión", "md": "Verás `Token has expired`. No es un fallo, es el diseño: en **tu terminal** ejecuta `aws sso login --profile admin`."},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Arranque de sesión: cada vez que te sientes a trabajar", "code": ARRANQUE},
            ]},
            # --------------------------------------------------------------- plataformas
            {"id": "dbx", "fase": "3 · Plataformas", "titulo": "Databricks Free Edition y prueba de conectividad", "tiempo": "40 min", "bloques": [
                {"t": "txt", "md": """Databricks Free Edition es **gratis y sin tarjeta**, pero con límites: usa cómputo *serverless*, un SQL warehouse pequeño, pocas tareas en paralelo y **acceso a internet restringido a dominios permitidos**. Además, la documentación **no aclara** si puedes conectar tus propios buckets de S3.

No lo suponemos: **lo probamos**. Lo que descubras decide cómo haremos las Misiones 06 y 12."""},
                {"t": "consola", "donde": "databricks", "titulo": "Crear el workspace y un notebook", "pasos": [
                    "Busca **Databricks Free Edition**, regístrate (correo, Google o Microsoft) y entra a tu workspace.",
                    "**+ New → Notebook**. Arriba, en *Connect*, elige **Serverless**. Lenguaje: Python.",
                    "Pega el código de abajo en una celda y ejecútalo (**Shift + Enter**).",
                ]},
                {"t": "code", "lang": "python", "donde": "databricks", "titulo": "Pruebas 1 a 3", "code": DBX_TESTS},
                {"t": "tarea", "md": "Crea en tu repositorio `docs/databricks-hallazgos.md` con una tabla: **prueba · resultado (OK/FALLA) · mensaje exacto**. Si alguna falla, copia el error tal cual."},
                {"t": "consola", "donde": "databricks", "titulo": "Prueba 4 (mirar, sin crear nada todavía)", "pasos": [
                    "En el menú izquierdo abre **Catalog** y busca la sección **External Data** (o *External locations / Credentials*).",
                    "Anota: ¿existe la opción de **crear** una credencial o una external location? ¿Está deshabilitada? ¿Qué dice?",
                ]},
                {"t": "hint", "niveles": [
                    "Si una URL falla, el error suele decir si es **DNS/red** (dominio no permitido) o **HTTP** (el servidor te rechazó). Son causas distintas.",
                    "Un `403` desde un dominio que desde tu laptop sí funciona suele significar restricción del lado de la plataforma o de la cabecera `User-Agent`.",
                    "No hace falta que todo funcione. Hace falta que **sepas** qué funciona y tengas un plan B por escrito.",
                ]},
                {"t": "ask", "md": "¿Qué cambia en tu plan de estudio si GH Archive no se puede descargar desde Databricks? ¿Qué harías para seguir adelante sin pagar?"},
            ]},
            {"id": "snow", "fase": "3 · Plataformas", "titulo": "Snowflake: léelo hoy, actívalo en la Misión 02", "tiempo": "15 min", "bloques": [
                {"t": "txt", "md": """La prueba gratuita de Snowflake dura **30 días desde que te registras (o hasta consumir el saldo gratis)**. Después la cuenta se suspende hasta que añadas un método de pago. Si te registras hoy y haces la Misión 02 dentro de un mes, **pierdes la prueba sin haberla usado**.

Por eso la regla es: **actívala justo antes de la Misión 02** y agrupa tus misiones de Snowflake en esa ventana."""},
                {"t": "nota", "titulo": "Qué elegirás al registrarte (guárdalo)", "md": "- **Edición**: Enterprise (necesitas funciones como enmascaramiento de datos para la Misión 18).\n- **Nube y región**: AWS, la más cercana a tu región de AWS.\n- **MFA**: app autenticadora o passkey (Duo no está disponible en cuentas de prueba).\n- Algunas funciones (IA, red externa) **no están en la prueba**."},
                {"t": "tarea", "md": "En `docs/relojes.md` escribe una tabla con **qué se agota y cuándo**: créditos de AWS (fecha de *Credits*), prueba de Snowflake (30 días), cuotas de Databricks Free Edition (diarias). Añade **la fecha** en que activarás Snowflake y qué misiones harás dentro de esos 30 días."},
                {"t": "cost", "md": "Cuando la prueba termine, seguir usando Snowflake cuesta dinero por uso. Está bien, siempre que lo decidas con el costo a la vista, tengas un *resource monitor* y apagues el warehouse (lo verás en la Misión 02)."},
            ]},
            # --------------------------------------------------------------- calentamiento
            {"id": "warm", "fase": "4 · Calentamiento", "titulo": "Terminal + S3, y tu primer teardown", "tiempo": "30 min", "bloques": [
                {"t": "txt", "md": "Vas a crear un bucket **de prueba**, usarlo con la CLI y **borrarlo**. Así practicas el ciclo completo (crear → usar → eliminar) antes de la primera misión."},
                {"t": "consola", "donde": "aws", "titulo": "Bucket de prueba (consola)", "pasos": [
                    "Entra por el portal de acceso con tu usuario SSO → tu cuenta → **Management console**. Región **us-east-1**.",
                    "**S3 → Create bucket**. Nombre `delab-sala-<tus-iniciales>-<4 números>`. Deja todo por defecto (ACLs deshabilitadas, *Block all public access* activado).",
                ]},
                {"t": "tarea", "md": "**Reto de terminal (sin mirar la página *CLI básico*)**: descarga el CSV de zonas, cuenta sus líneas, mira las 3 primeras, súbelo a tu bucket de prueba y comprueba su tamaño en S3. Escribe los comandos que usaste en `docs/comandos.md`.", "lang": "bash", "donde": "local", "titulo": "Pistas de herramientas", "code": PISTAS_RETO},
                {"t": "hint", "niveles": [
                    "Primero crea la carpeta `data/` (está en tu `.gitignore`). Los datos no van al repositorio.",
                    "`curl -fSL -o data/taxi_zone_lookup.csv https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv`",
                    "`wc -l data/taxi_zone_lookup.csv` → 266 líneas (265 zonas + encabezado). `aws s3api head-object` muestra `ContentLength: 12331`.",
                ]},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Sube un archivo pequeño para la Prueba 4", "code": SUBIR_HOLA},
                {"t": "consola", "donde": "databricks", "titulo": "Prueba 4 de Databricks (opcional ahora)", "pasos": [
                    "En tu notebook de Databricks, pega el código de abajo en una celda nueva y cambia `TU-BUCKET-DE-PRUEBA` por el nombre de tu bucket.",
                    "Ejecútala y copia el **mensaje exacto** que devuelva, tenga éxito o no. Anótalo en `docs/databricks-hallazgos.md`.",
                ]},
                {"t": "code", "lang": "python", "donde": "databricks", "titulo": "Prueba 4 · Databricks", "code": DBX_S3},
                {"t": "code", "lang": "bash", "donde": "local", "titulo": "Teardown de la Sala", "code": TEARDOWN_SALA},
                {"t": "check", "md": "`aws s3 ls` ya no lista tu bucket de prueba, el bucket tampoco aparece en la consola de S3 y tienes `docs/comandos.md` con tus comandos."},
            ]},
        ],
        "decision": {
            "titulo": "Cómo conectarás Databricks con tus datos",
            "contexto": "Según lo que viste en las pruebas, elige el plan para las Misiones 06 y 12. No hay una respuesta correcta: hay una **mejor justificada con evidencia**.",
            "opciones": [
                {"id": "A", "nombre": "Volúmenes de Unity Catalog", "desc": "Los datos viven en un Volume del workspace. Los subes desde tu laptop o los descargas desde un dominio permitido.", "pros": "Gratis, sin credenciales de AWS, funciona con Free Edition.", "contras": "No practicas el acceso a S3 desde Databricks; los datos no viven en tu lake."},
                {"id": "B", "nombre": "S3 con credencial y external location", "desc": "Databricks lee y escribe en tu bucket mediante un rol de IAM.", "pros": "Es lo que hacen los equipos reales; un solo lake para todos los motores.", "contras": "Solo si tu plan lo permite; más configuración de IAM y confianza entre cuentas."},
                {"id": "C", "nombre": "Workspace de pago o prueba sobre tu cuenta AWS", "desc": "Un workspace Databricks en AWS con prueba o pago por uso.", "pros": "Sin limitaciones de la edición gratuita.", "contras": "Costo de Databricks **y** de AWS; requiere teardown estricto."},
            ],
            "instruccion": "En cada celda describe cómo se ve el plan **en tu cuenta** a partir de tus hallazgos (qué pasó, qué mensaje viste, qué costaría).",
            "filas": [
                "¿Pudo alcanzar los dominios públicos? (prueba 2)",
                "¿Creaste un Volume y leíste de él? (prueba 3)",
                "¿Aparece la opción de crear credenciales o external locations? (prueba 4)",
                "Mensaje exacto al leer tu bucket de S3",
                "Costo esperado del plan",
                "Riesgo que más te preocupa",
            ],
        },
        "cierre": {
            "entrega": [
                "MFA activo en la cuenta raíz y **0 access keys de root** (evidencia: *Security credentials*).",
                "Presupuesto `delab-mensual` con tu correo y la **fecha de vencimiento de tus créditos** anotada.",
                "`aws sts get-caller-identity --profile admin` responde con un rol de SSO y **no existe** `~/.aws/credentials`.",
                "Repositorio privado `de-lab` en GitHub con 2FA, un `.gitignore` que cubre datos y secretos, primer commit y tu evaluador como colaborador.",
                "`docs/databricks-hallazgos.md` con resultados y **mensajes de error reales**, y tu plan elegido (A/B/C) con justificación.",
                "`docs/relojes.md` con la fecha de activación de Snowflake y qué se agota y cuándo.",
                "Bucket de prueba creado, usado desde la CLI y **eliminado**.",
            ],
            "teardown": [
                {"t": "Bucket de prueba eliminado (vacío y borrado).", "code": "aws s3 rb s3://TU-BUCKET-DE-PRUEBA --force --profile admin", "lang": "bash", "donde": "local", "titulo": "borrar bucket de prueba"},
                {"t": "Archivos locales de prueba borrados (`data/taxi_zone_lookup.csv`)."},
                {"t": "Nada más cuesta: Databricks Free Edition y IAM/Budgets son gratuitos. Verifica en *Billing* mañana que no hay cargos nuevos."},
            ],
            "retro": [
                "¿Qué paso te costó más y por qué?",
                "Si tuvieras que repetir esta configuración en una cuenta nueva, ¿qué harías distinto o más rápido?",
                "¿Qué riesgo te preocupa más hoy: costo, seguridad o tiempo?",
            ],
            "pitch": {
                "guia": "En 30 segundos explica **por qué no usamos llaves de acceso permanentes** y qué usamos en su lugar.",
                "ejemplo": "Usamos IAM Identity Center: inicio de sesión con MFA y credenciales temporales que caducan en horas. Una llave permanente puede filtrarse en un commit y seguir funcionando años...",
            },
            "practica": [
                {"en": "Why shouldn't you use the AWS root user for day-to-day work, and what do you use instead?", "es": "¿Por qué no se usa el usuario raíz de AWS en el día a día y qué se usa en su lugar?"},
                {"en": "How would you protect a cloud account from a surprise bill? Name at least three mechanisms.", "es": "¿Cómo protegerías una cuenta en la nube de una factura sorpresa? Nombra al menos tres mecanismos."},
                {"en": "What is the difference between long-lived access keys and temporary credentials, and why does it matter?", "es": "¿Qué diferencia hay entre llaves de acceso permanentes y credenciales temporales, y por qué importa?"},
            ],
            "reunion": """En tu reunión (20 min) tendrás abiertos y listos para mostrar:

- **Security credentials** (MFA) y **Budgets**.
- Tu terminal ejecutando `aws sts get-caller-identity` y mostrando que **no** hay archivo `credentials`.
- Tu repositorio en GitHub y tu `docs/databricks-hallazgos.md`.

Prepárate para responder preguntas **abiertas** como “¿qué harías si…?”. No hay trampa: es una conversación.""",
        },
    },

    # =========================================================================
    "evaluador": {
        "resumen": """La Sala **no** es un examen técnico profundo: confirma que el estudiante trabaja de forma **segura y consciente del costo desde el día 1**. Dedica ~20 min.

Pide ver las pantallas **en vivo**, no capturas. Lo más importante: que entienda el **porqué** de SSO frente a llaves, y que haya **probado** Databricks en lugar de suponer.""",
        "conceptos_nucleo": [
            {"k": "IAM", "nombre": "IAM y credenciales temporales (SSO)", "insignia": "🔐 Sin llaves"},
            {"k": "Least privilege", "nombre": "Mínimo privilegio y cuenta raíz", "insignia": "🛡️ Mínimo privilegio"},
            {"k": "FinOps", "nombre": "Control de costos desde el día 1", "insignia": "💸 Costo bajo control"},
        ],
        "checklist": [
            {"id": "c1", "item": "Cuenta raíz protegida con MFA y **sin access keys**", "verificar": "Pídele abrir *Security credentials* con la cuenta raíz (o ver la evidencia reciente).", "rojas": "Sin MFA; existe una access key de root; usa la raíz para el trabajo diario.", "pts": 8},
            {"id": "c2", "item": "Presupuesto con alertas y créditos anotados", "verificar": "Abre *Budgets* y *Credits*. Debe tener correo configurado y saber la fecha de vencimiento.", "rojas": "Sin presupuesto; no sabe cuánto crédito tiene.", "pts": 8},
            {"id": "c3", "item": "SSO funcionando; **sin llaves en disco**", "verificar": "`aws sts get-caller-identity --profile admin`; `ls ~/.aws` (no debe existir `credentials`).", "rojas": "Hay archivo `credentials` con claves; usa un IAM user con llaves.", "pts": 10},
            {"id": "c4", "item": "Herramientas locales y proyecto base con `.gitignore`", "verificar": "`git --version`, `uv --version`, `jq --version`, `aws --version`; revisa que el `.gitignore` cubra datos (`data/`, `*.csv`, `*.parquet`) y secretos (`.env`, `.aws/`).", "rojas": "`.gitignore` sin `.env`, `data/` o `.aws/`; hay datos o archivos `.csv`/`.parquet` en el repositorio.", "pts": 4},
            {"id": "c5", "item": "GitHub: 2FA, repo privado, primer commit sin secretos", "verificar": "Ver el repo, el 2FA activo y `git log -p` (busca secretos).", "rojas": "Repo público sin querer; commits con llaves o datos.", "pts": 5},
            {"id": "c6", "item": "Hallazgos de Databricks con mensajes reales y plan elegido", "verificar": "Lee `docs/databricks-hallazgos.md`: ¿hay mensajes de error literales? ¿El plan A/B/C se justifica con ellos?", "rojas": "Tabla con “OK” genéricos; plan copiado de la guía; sin pruebas hechas.", "pts": 8},
            {"id": "c7", "item": "Bucket de prueba creado, usado con CLI y **eliminado**", "verificar": "`aws s3 ls` no debe mostrarlo; `docs/comandos.md` con los comandos.", "rojas": "El bucket sigue existiendo; no hizo el reto de terminal.", "pts": 5},
            {"id": "c8", "item": "Relojes y costos documentados (Snowflake 30 días, créditos AWS, cuotas)", "verificar": "Lee `docs/relojes.md`: fecha de activación de Snowflake y misiones planeadas.", "rojas": "Se registró en Snowflake sin plan; no conoce las fechas de vencimiento.", "pts": 2},
        ],
        "preguntas": [
            {"id": "S0-1", "tipo": "concepto", "es": "Explícame cómo inicia sesión tu terminal en AWS. ¿Qué queda guardado en tu disco y cuánto dura?",
             "en": "Walk me through how your terminal authenticates to AWS. What is stored on your disk and how long does it last?",
             "intencion": "Verifica que entiende **credenciales temporales** frente a llaves permanentes y no lo hizo por copia.",
             "anclas": {1: "Dice “con mi usuario”; no distingue sesión de llave.", 2: "Sabe que usa SSO pero no explica qué se guarda ni que caduca.", 3: "Explica `aws sso login`, token en caché, credenciales temporales de horas, ausencia de `credentials`, y MFA.", 4: "Además contrasta con access keys (fuga, rotación), explica `source_profile`/asumir roles y cómo sería en CI (OIDC)."},
             "errores": ["Confundir el token de SSO con una llave", "Creer que MFA protege la llave"],
             "repreguntas": ["¿Qué pasa si te roban la laptop?", "¿Cómo lo harías en una automatización sin navegador?"]},
            {"id": "S0-2", "tipo": "escenario", "es": "Mañana llega una factura de 200 dólares y no sabes por qué. ¿Por dónde empiezas a investigar, y qué habrías configurado antes para que no pasara?",
             "en": "Tomorrow a 200-dollar bill shows up and you don't know why. Where do you start investigating, and what should you have set up beforehand?",
             "intencion": "Evalúa **FinOps práctico**: observabilidad de costos y controles preventivos.",
             "anclas": {1: "“Contactaría a AWS.”", 2: "Menciona mirar la factura pero no sabe dónde ni cómo atribuir.", 3: "Cost Explorer agrupado por servicio/región/etiqueta, mira recursos olvidados, y cita presupuestos, límites y teardown.", 4: "Distingue controles que avisan y que frenan, usa etiquetas y alarmas, propone política de teardown y revisión a las 24 h."},
             "errores": ["Pensar que un presupuesto detiene el gasto", "Ignorar los recursos en otras regiones"],
             "repreguntas": ["¿Y si el gasto está en una región que nunca usas?", "¿Cómo lo repartirías entre dos proyectos?"]},
            {"id": "S0-3", "tipo": "tradeoff", "es": "Elegiste un plan de AWS (gratuito o de pago). ¿Qué consideraste y cuándo cambiarías de decisión?",
             "en": "You picked an AWS plan (free or paid). What did you weigh, and when would you change your mind?",
             "intencion": "Comprueba una decisión **informada** de costo/riesgo, no “lo que dijo la guía”.",
             "anclas": {1: "“La guía lo recomendaba.”", 2: "Menciona el costo pero no los límites del plan gratuito.", 3: "Compara duración, créditos, cierre de cuenta y efecto de Organizations/Identity Center.", 4: "Anticipa el fin de créditos, define un umbral de gasto y propone alternativas si los límites cambian."},
             "errores": ["No saber qué pasa al agotar los créditos"],
             "repreguntas": ["¿Qué harías si los créditos se acaban a mitad del programa?"]},
            {"id": "S0-4", "tipo": "depuracion", "es": "En Databricks una prueba falló. ¿Cómo distingues entre un permiso que te falta, una función que tu plan no incluye y un problema de red?",
             "en": "A test failed in Databricks. How do you tell apart a missing permission, a feature your plan doesn't include, and a network problem?",
             "intencion": "Evalúa **diagnóstico** con mensajes de error y método, no prueba y error.",
             "anclas": {1: "“Vuelvo a intentarlo.”", 2: "Lee el error pero no clasifica la causa.", 3: "Clasifica por tipo de error (DNS/HTTP/permiso/no soportado), prueba aislada y contraste con otra red/herramienta.", 4: "Plantea hipótesis ordenadas, reduce variables y documenta una matriz de hallazgos reproducible."},
             "errores": ["Asumir que todo error de acceso es de IAM"],
             "repreguntas": ["¿Qué probarías desde tu laptop para comparar?"]},
            {"id": "S0-5", "tipo": "conducta", "es": "Ves una llave de acceso en el repositorio de un compañero. ¿Qué haces en los primeros 10 minutos?",
             "en": "You spot an access key in a teammate's repository. What do you do in the first 10 minutes?",
             "intencion": "Mide criterio ante **incidentes de seguridad** y comunicación sin culpas.",
             "anclas": {1: "“Se la borro del repo.”", 2: "Avisa y borra, sin revocar.", 3: "Revoca/rota primero, avisa, revisa uso (CloudTrail), limpia historial después.", 4: "Además propone prevención (escaneo de secretos, pre-commit, SSO) y un postmortem sin culpas."},
             "errores": ["Borrar el archivo y creer que se resolvió", "Culpar a la persona"],
             "repreguntas": ["¿Cómo sabes si alguien usó esa llave?"]},
        ],
        "cartas": [
            {"titulo": "Robo de laptop", "giro": "Te roban la laptop con tu sesión abierta.", "pregunta": "¿Qué haces primero y qué limita el daño por diseño?", "buscar": "Credenciales temporales, revocar sesiones SSO, MFA, mínimo privilegio, cifrado de disco."},
            {"titulo": "Colaborador temporal", "giro": "Alguien necesita acceso a tu cuenta por 2 días.", "pregunta": "¿Cómo se lo das sin compartir credenciales?", "buscar": "Usuario propio en Identity Center, permission set limitado, caducidad."},
            {"titulo": "La cuenta de todos", "giro": "El equipo comparte una sola cuenta de AWS de pruebas.", "pregunta": "¿Qué problemas aparecen y cómo los evitas?", "buscar": "Cuentas/entornos separados, etiquetas, presupuestos por proyecto, roles."},
        ],
        "clave": [
            {"titulo": "Qué debe verse en pantalla", "md": """- `aws sts get-caller-identity --profile admin` → JSON con `Account` y `Arn` del estilo `arn:aws:sts::<cuenta>:assumed-role/AWSReservedSSO_AdministratorAccess_xxxx/<usuario>`.
- `ls ~/.aws` → `config` y la carpeta `sso/`; **no** `credentials`.
- *Budgets* → `delab-mensual` con correo; *Credits* → saldo y fecha de vencimiento.
- *Security credentials* (root) → MFA asignado; Access keys: 0."""},
            {"titulo": "Banderas rojas frecuentes", "md": """- Claves en `~/.aws/credentials` o en variables de entorno **pegadas en el código**.
- Usó la cuenta raíz para la consola “porque era más rápido”.
- `.gitignore` creado **después** de subir datos.
- Cree que “gratis” significa “sin riesgo de costo”."""},
        ],
        "soluciones": [
            {"titulo": "Acceso a AWS", "d": "- **IAM Identity Center + `aws configure sso`** (recomendado).\n- Un IAM user con MFA y llaves: **no se acepta** en este programa aunque funcione."},
            {"titulo": "Cuándo activar Snowflake", "d": "- Al empezar la Misión 02 (recomendado).\n- Hoy, si empieza la Misión 02 en menos de una semana.\n- Cualquier otra fecha **sin plan** es una bandera roja."},
            {"titulo": "Databricks y datos", "d": "- Plan A (Volumes) si el plan gratuito bloquea S3.\n- Plan B si las pruebas muestran que se puede.\n- Plan C solo con costo asumido y justificado."},
        ],
        "referencia": [
            {"archivo": ".gitignore", "lang": "text", "code": GITIGNORE},
            {"archivo": "~/.aws/config", "lang": "ini", "code": AWS_CONFIG},
        ],
        "pistas": [
            "Abre con: “cuéntame qué fue lo más difícil de montar y cómo lo resolviste”. Escucha dónde se detuvo.",
            "No aceptes capturas antiguas: pide ver **en vivo** MFA, Budgets y el comando de identidad.",
            "Pregunta **dónde** ejecutó cada comando: debe ser su terminal local con el perfil SSO. Si menciona CloudShell o la consola web para comandos, pregunta por qué.",
            "Si no probó Databricks y supuso el plan, dale la oportunidad de probarlo en la reunión: es un buen ejercicio.",
            "Esta misión es corta: no profundices en servicios que aún no ha usado.",
        ],
    },
}
