# -*- coding: utf-8 -*-
"""Banco de preguntas · Airflow."""

BANCO = [
    {
        "id": "AIR-01", "area": "Airflow", "tipo": "diseno", "proyectos": [3, 5],
        "es": "¿Cómo diseñarías en Airflow 3 un DAG diario para un pipeline de datos? ¿Qué va dentro de cada tarea, cómo pasas información entre ellas y cuándo usarías assets en lugar de solo un horario?",
        "en": "How would you design a daily DAG for a data pipeline in Airflow 3? What goes inside each task, how do you pass information between them, and when would you use assets instead of just a schedule?",
        "intencion": "Evalúa el diseño de un DAG moderno: tareas pequeñas e idempotentes, paso de referencias (no de datos) y dependencias por datos.",
        "anclas": {
            1: "Una sola tarea enorme que hace todo.",
            2: "Divide en tareas, pero pasa datos grandes entre ellas o no sabe cuándo usar sensores.",
            3: "Tareas pequeñas e idempotentes con TaskFlow; pasa solo referencias (rutas, identificadores) por XCom y deja los datos en almacenamiento externo; usa *assets* para disparar un DAG cuando el dato está listo; explica reintentos, timeouts y *backfill*.",
            4: "Además discute concurrencia y *pools*, alertas y SLAs, operadores diferibles en vez de sensores que ocupan workers, versionado de DAGs y pruebas del DAG (importación y estructura).",
        },
        "errores": [
            "Pasar DataFrames enteros por XCom",
            "Poner lógica pesada en el código de nivel superior del DAG",
            "Tareas que no son idempotentes",
        ],
        "repreguntas": [
            "¿Qué pasa con una tarea que se ejecuta dos veces?",
            "¿Cómo disparas otro DAG cuando el dato está listo?",
            "¿Qué va fuera de las funciones de las tareas y por qué?",
        ],
    },
    {
        "id": "AIR-02", "area": "Airflow", "tipo": "escenario", "proyectos": [3, 5, 15],
        "es": "Descubres un error en una transformación y debes recalcular los últimos dos meses. ¿Cómo lo haces con Airflow sin duplicar datos ni saturar los sistemas?",
        "en": "You discover a bug in a transformation and must recompute the last two months. How do you do it with Airflow without duplicating data or overloading the systems?",
        "intencion": "Mide si el estudiante entiende el *backfill* seguro: intervalos de datos, idempotencia, concurrencia limitada y comunicación a los consumidores.",
        "anclas": {
            1: "Borra todo y vuelve a ejecutar a mano.",
            2: "Sabe que existe el backfill, pero no cómo asegurar que sea seguro.",
            3: "Hace un backfill por intervalos de datos con tareas idempotentes (cada intervalo reemplaza su partición), limita la concurrencia (`max_active_runs`, *pools*), valida conteos antes y después, avisa a los consumidores y distingue la fecha lógica de la fecha en que corre.",
            4: "Además planea el orden (de lo viejo a lo nuevo), qué hacer con lo que depende aguas abajo, el costo del recálculo, la estrategia de escritura (reemplazo de partición o `MERGE`) y cómo evitar que la programación normal compita con el backfill.",
        },
        "errores": [
            "Tareas que usan la hora actual en lugar de la fecha lógica",
            "No limitar la concurrencia y saturar la fuente",
            "Duplicar datos por usar `INSERT` sin reemplazar",
        ],
        "repreguntas": [
            "¿Qué significa la fecha lógica de una ejecución?",
            "¿Cómo te aseguras de no duplicar?",
            "¿Qué ven los consumidores mientras recalculas?",
        ],
    },
    {
        "id": "AIR-03", "area": "Airflow", "tipo": "depuracion", "proyectos": [3, 16],
        "es": "Son las 3 a.m. y falla el DAG del que dependen los reportes de la mañana. ¿Qué haces primero y cómo diseñaste el pipeline para que esa noche sea menos dolorosa?",
        "en": "It's 3 a.m. and the DAG that the morning reports depend on has failed. What do you do first, and how did you design the pipeline to make that night less painful?",
        "intencion": "Evalúa la respuesta operativa: clasificar la falla, decidir entre reintentar o escalar, comunicar el impacto y haber diseñado para fallar bien.",
        "anclas": {
            1: "Reinicia todo hasta que funcione.",
            2: "Mira los logs, pero no distingue una falla transitoria de un error de datos o de código.",
            3: "Lee el log de la tarea que falló, clasifica la causa (infraestructura, datos, código, dependencia externa), reintenta solo si es transitoria y comunica impacto y hora estimada. El DAG ya tenía reintentos con backoff, alertas, tareas idempotentes y un *runbook*.",
            4: "Además prioriza qué reportes recuperar primero, evita reejecuciones masivas, hace un postmortem con acciones preventivas y alerta por frescura del dato (SLA), no solo por tarea fallida.",
        },
        "errores": [
            "Reejecutar todo el DAG sin entender la causa",
            "Alertas que nadie lee",
            "Sin *runbook* ni responsable definido",
        ],
        "repreguntas": [
            "¿Qué diferencia hay entre alertar por una tarea fallida y por un dato desactualizado?",
            "¿Cómo decides entre reintentar y escalar?",
            "¿Qué cambiarías después del incidente?",
        ],
    },
    {
        "id": "AIR-04", "area": "Airflow", "tipo": "tradeoff", "proyectos": [3, 9, 21],
        "es": "¿Cuándo usarías Airflow, y cuándo algo más simple (un programador nativo) o más integrado (Workflows de Databricks, tareas de Snowflake)?",
        "en": "When would you use Airflow, and when something simpler (a native scheduler) or more integrated (Databricks Workflows, Snowflake tasks)?",
        "intencion": "Evalúa el criterio para elegir orquestación: complejidad de dependencias, costo de operar la herramienta y visibilidad entre sistemas.",
        "anclas": {
            1: "“Airflow para todo.”",
            2: "Conoce alternativas, pero no las compara.",
            3: "Compara por complejidad de dependencias, reintentos y observabilidad, backfills, costo de operar la plataforma (administrada o propia) y cuántos sistemas coordina. Elige herramientas nativas cuando todo vive en un solo motor.",
            4: "Además considera el costo de mantener Airflow, los límites de la herramienta nativa, la migración futura y el riesgo de tener varios planificadores sin una vista común.",
        },
        "errores": [
            "Operar un Airflow propio para un solo job",
            "Orquestar dentro del código sin visibilidad",
            "Dependencias ocultas entre planificadores distintos",
        ],
        "repreguntas": [
            "¿Qué señal te haría pasar de un programador simple a un orquestador?",
            "¿Qué pasa si el orquestador cae?",
            "¿Quién lo opera en tu equipo y qué cuesta?",
        ],
    },
]
