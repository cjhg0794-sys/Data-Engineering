# -*- coding: utf-8 -*-
"""Banco de preguntas · CLI y terminal."""

BANCO = [
    {
        "id": "CLI-01", "area": "CLI y terminal", "tipo": "concepto", "proyectos": [0, 1],
        "es": "Con la AWS CLI, ¿cómo verificas quién eres, qué perfil y región usa tu terminal, y cómo trabajas con varias cuentas sin tener llaves guardadas en el disco?",
        "en": "With the AWS CLI, how do you verify who you are and which profile and region your terminal is using, and how do you work with several accounts without keeping keys stored on disk?",
        "intencion": "Evalúa el manejo seguro de identidades en la CLI: perfiles, SSO, roles asumidos y credenciales temporales.",
        "anclas": {
            1: "Pega llaves directamente en la terminal.",
            2: "Conoce `aws configure`, pero guarda llaves de larga duración.",
            3: "Usa perfiles con SSO (`aws sso login`), verifica con `aws sts get-caller-identity`, sabe que perfil y región vienen de la configuración o de variables de entorno, y asume roles con `role_arn` y `source_profile`. Sabe que las credenciales temporales expiran.",
            4: "Además explica el orden de precedencia de las credenciales, depura con `--debug`, usa `--query` y `--output`, y evita depender del perfil por defecto en los scripts.",
        },
        "errores": [
            "Exportar llaves en variables que quedan en el historial de la terminal",
            "Operar sin saber en qué cuenta y región está",
            "Usar el perfil por defecto para tocar producción",
        ],
        "repreguntas": [
            "¿Qué comando usas para saber con qué identidad estás operando?",
            "¿Qué pasa cuando expira la sesión de SSO?",
            "¿Cómo evitas ejecutar algo en producción por error?",
        ],
    },
    {
        "id": "CLI-02", "area": "CLI y terminal", "tipo": "escenario", "proyectos": [4, 13],
        "es": "Tienes que revisar rápido un archivo grande de logs o de datos desde la terminal. ¿Qué herramientas usas (`head`, `grep`, `jq`, `wc`, `sort | uniq -c`) y cómo las combinas en un ejemplo real?",
        "en": "You need to quickly inspect a large log or data file from the terminal. Which tools do you use (head, grep, jq, wc, sort | uniq -c) and how do you combine them in a real example?",
        "intencion": "Evalúa la fluidez con la terminal para inspeccionar datos: pipes, filtros, conteos, JSON y la decisión de cuándo pasar a Python o SQL.",
        "anclas": {
            1: "Abre todo el archivo en un editor.",
            2: "Usa `head` o `grep` sueltos.",
            3: "Combina con pipes: inspecciona (`head`, `wc -l`), filtra (`grep`, `awk`), cuenta (`sort | uniq -c`) y procesa JSON con `jq`. Entiende stdin, stdout y la redirección, y evita cargar todo en memoria.",
            4: "Además deja el análisis reproducible en un script, usa `set -euo pipefail`, trabaja con archivos comprimidos (`zcat`) y sabe cuándo conviene pasar a DuckDB o a Python por claridad.",
        },
        "errores": [
            "Modificar el archivo original mientras lo inspecciona",
            "Scripts sin manejo de errores",
            "No conocer `jq` para trabajar con JSON",
        ],
        "repreguntas": [
            "¿Cómo cuentas cuántas líneas tienen un error y de qué tipo?",
            "¿Cómo guardas el resultado sin perder el original?",
            "¿Cuándo dejarías la terminal y pasarías a Python o SQL?",
        ],
    },
    {
        "id": "CLI-03", "area": "CLI y terminal", "tipo": "depuracion", "proyectos": [1, 5],
        "es": "Escribiste un script de shell que descarga, transforma y sube archivos. ¿Qué haces para que sea seguro y se pueda repetir sin dañar nada?",
        "en": "You wrote a shell script that downloads, transforms and uploads files. What do you do to make it safe and repeatable without breaking anything?",
        "intencion": "Evalúa el hábito de escribir scripts defensivos: detener ante errores, entrecomillar, simular antes de borrar y diseñar para repetirse.",
        "anclas": {
            1: "Un script lineal sin controles.",
            2: "Conoce `if` y `for`, pero el script sigue ejecutando después de un error.",
            3: "Usa `set -euo pipefail`, entrecomilla las variables, revisa los códigos de salida, simula antes de borrar o sobrescribir (`--dryrun`), registra lo que hace y lo diseña para repetirse (idempotente).",
            4: "Además usa `trap` para limpiar, evita ejecuciones simultáneas con un bloqueo, prueba el script con datos de ejemplo y sabe cuándo migrarlo a Python.",
        },
        "errores": [
            "Variables sin comillas que contienen espacios",
            "`rm -rf` con una variable vacía",
            "No detener el script ante errores",
        ],
        "repreguntas": [
            "¿Qué pasa si una variable está vacía en un `rm -rf`?",
            "¿Cómo pruebas el script sin afectar datos reales?",
            "¿Cuándo un script de shell deja de ser la herramienta adecuada?",
        ],
    },
]
