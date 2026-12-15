# -*- coding: utf-8 -*-
"""Banco de preguntas · Python."""

BANCO = [
    {
        "id": "PY-01", "area": "Python", "tipo": "escenario", "proyectos": [13],
        "es": "Debes extraer datos de una API paginada con límites de tasa y errores intermitentes. ¿Cómo estructuras el código en Python para que sea robusto y se pueda reanudar?",
        "en": "You must extract data from a paginated API with rate limits and flaky responses. How do you structure the Python code so it's robust and resumable?",
        "intencion": "Evalúa el diseño de una extracción resiliente: reintentos selectivos, paginación, punto de reanudación (*checkpoint*) y escritura idempotente.",
        "anclas": {
            1: "Un bucle que llama a la API sin manejo de errores ni límites.",
            2: "Agrega `try/except` y `sleep`, pero reintenta todo igual, sin límite y sin guardar el progreso.",
            3: "Reintentos con *exponential backoff* y *jitter* solo para errores transitorios (429/5xx), respeta `Retry-After`, usa timeouts y una sesión reutilizada, pagina con cursor, guarda un checkpoint para reanudar y escribe de forma idempotente.",
            4: "Además separa extracción de carga, limita la concurrencia, usa un *circuit breaker* y una *dead-letter queue* para páginas que fallan siempre, expone métricas (páginas, errores, latencia) y prueba contra una API simulada.",
        },
        "errores": [
            "Reintentar errores permanentes (400, 401, 404)",
            "No poner timeouts a las llamadas",
            "Guardar el progreso solo en memoria",
        ],
        "repreguntas": [
            "¿Qué pasa si el proceso muere a la mitad de la ejecución?",
            "¿Cómo evitas duplicados al reanudar?",
            "¿Cuándo dejarías de reintentar y qué haces con lo pendiente?",
        ],
    },
    {
        "id": "PY-02", "area": "Python", "tipo": "tradeoff", "proyectos": [9, 14],
        "es": "Te llega un archivo que no cabe en la memoria de tu máquina y lo necesitan limpio para mañana. ¿Qué opciones evalúas y cómo decides?",
        "en": "You receive a file that doesn't fit in your machine's memory and it needs to be cleaned by tomorrow. What options do you consider and how do you decide?",
        "intencion": "Evalúa el criterio de dimensionamiento: usar la herramienta más simple que cumple, sin saltar a un clúster por reflejo.",
        "anclas": {
            1: "Dice “compraría más memoria” o “usaría Spark” sin analizar el problema.",
            2: "Conoce `chunksize` de pandas o menciona Spark, pero no compara opciones.",
            3: "Compara: leer por partes, convertir a un formato columnar y leer solo las columnas necesarias, motores que ejecutan fuera de memoria (DuckDB, Polars) y Spark o un warehouse si hay que paralelizar o compartir. Decide según tamaño, frecuencia y quién consume.",
            4: "Además mide con una muestra (tiempo, memoria, costo), pregunta por el uso posterior del dato y explica cuándo distribuir ya no se puede evitar y qué cuesta operar un clúster para algo que cabe en una máquina.",
        },
        "errores": [
            "Saltar a un clúster por reflejo",
            "Leer todas las columnas con tipos inferidos en vez de declarar los necesarios",
            "No considerar el formato de entrada (CSV vs Parquet)",
        ],
        "repreguntas": [
            "¿Qué cambia si el archivo llega cada hora?",
            "¿Cómo reducirías el uso de memoria sin cambiar de herramienta?",
            "¿Cuándo sí necesitarías un clúster?",
        ],
    },
    {
        "id": "PY-03", "area": "Python", "tipo": "concepto", "proyectos": [5, 21],
        "es": "¿Cómo pruebas el código de un pipeline de datos en Python? ¿Qué pruebas escribes, cuáles no, y cómo evitas depender de la nube o de datos reales?",
        "en": "How do you test the code of a data pipeline in Python? What tests do you write, which ones don't you, and how do you avoid depending on the cloud or real data?",
        "intencion": "Mide si separa la lógica pura de la E/S, elige qué probar con criterio y prueba propiedades propias de los pipelines (idempotencia, esquema).",
        "anclas": {
            1: "“Lo corro y veo si funciona.”",
            2: "Menciona `pytest`, pero solo prueba el camino feliz o prueba contra la nube real.",
            3: "Separa transformaciones (lógica pura) de la E/S, las prueba con datos pequeños y casos borde (nulos, duplicados, vacíos), usa dobles de prueba para S3 o APIs y deja una prueba de integración pequeña.",
            4: "Además prueba la idempotencia (correr dos veces), valida esquema o contratos, genera datos de prueba con propiedades, integra las pruebas a las revisiones de código y sabe qué no vale la pena probar.",
        },
        "errores": [
            "Probar solo con datos “felices”",
            "Mockear tanto que la prueba ya no prueba nada",
            "Pruebas que dependen del reloj o de datos reales que cambian",
        ],
        "repreguntas": [
            "¿Cómo pruebas que correr dos veces no duplica?",
            "¿Qué casos borde pondrías en una función que limpia fechas?",
            "¿Qué no probarías y por qué?",
        ],
    },
    {
        "id": "PY-04", "area": "Python", "tipo": "diseno", "proyectos": [1, 18, 21],
        "es": "¿Cómo manejas la configuración y los secretos en un proyecto de datos en Python para que el mismo código corra en tu laptop, en pruebas y en producción?",
        "en": "How do you handle configuration and secrets in a Python data project so the same code runs on your laptop, in testing and in production?",
        "intencion": "Evalúa la separación entre configuración y secretos, y el uso de credenciales temporales en lugar de llaves guardadas.",
        "anclas": {
            1: "Escribe nombres de bucket, contraseñas o llaves directamente en el código.",
            2: "Usa variables de entorno, pero guarda secretos en un archivo versionado o los imprime en los logs.",
            3: "Separa configuración (variables de entorno o un archivo por entorno) de secretos (gestor de secretos o roles/SSO, sin llaves en disco). Valida la configuración al arrancar y mantiene `.env` fuera del repositorio.",
            4: "Además describe qué hacer si un secreto se filtra (revocar, rotar, revisar accesos), usa credenciales de corta duración, valida la configuración con tipos y separa los permisos por entorno.",
        },
        "errores": [
            "Subir un archivo `.env` al repositorio",
            "Imprimir la configuración completa (con secretos) en los logs",
            "Reutilizar la misma credencial en todos los entornos",
        ],
        "repreguntas": [
            "¿Qué haces si hoy subiste un secreto por error?",
            "¿Cómo accede tu código a S3 sin llaves en el disco?",
            "¿Cómo detectas secretos en un commit antes de que lleguen a GitHub?",
        ],
    },
]
