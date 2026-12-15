# -*- coding: utf-8 -*-
"""Banco de preguntas · dbt."""

BANCO = [
    {
        "id": "DBT-01", "area": "dbt", "tipo": "concepto", "proyectos": [23],
        "es": "Explícame qué problema resuelve dbt, qué es un *modelo* y en qué se diferencia de escribir SQL en un script. ¿Cuándo NO usarías dbt?",
        "en": "Explain what problem dbt solves, what a model is, and how it differs from writing SQL in a script. When would you NOT use dbt?",
        "intencion": "Evalúa si entiende dbt como la capa de transformación (la T de ELT) con dependencias, pruebas y documentación, y si conoce sus límites.",
        "anclas": {
            1: "“Es una herramienta para ejecutar SQL.”",
            2: "Sabe que hay modelos y `ref()`, pero no su valor (dependencias, pruebas, documentación).",
            3: "dbt hace la T de ELT: modelos SQL versionados, grafo de dependencias con `ref()`, materializaciones, pruebas, documentación y linaje. Reemplaza scripts sueltos con orden manual. No extrae ni carga datos ni orquesta por sí mismo, y no lo usaría para lógica que no sea SQL.",
            4: "Además compara con procedimientos almacenados o tablas dinámicas, discute las convenciones de capas (staging, intermediate, marts), el costo de recomputar y cuándo el equipo no lo necesita.",
        },
        "errores": [
            "Creer que dbt mueve datos",
            "Un modelo enorme que lo hace todo",
            "Proyectos sin pruebas",
        ],
        "repreguntas": [
            "¿Qué hace `ref()` por ti?",
            "¿Qué ganas con un grafo de dependencias?",
            "¿Qué hace dbt y qué hace el orquestador?",
        ],
    },
    {
        "id": "DBT-02", "area": "dbt", "tipo": "tradeoff", "proyectos": [23],
        "es": "Un modelo de dbt tarda mucho y cada ejecución es cara. ¿Qué materialización eliges (view, table, incremental, snapshot) y qué riesgos tiene la incremental?",
        "en": "A dbt model runs for a long time and every run is expensive. Which materialization do you choose (view, table, incremental, snapshot) and what are the risks of incremental?",
        "intencion": "Evalúa el criterio para elegir materializaciones y la conciencia de los riesgos de procesar solo lo nuevo (tardíos, cambios históricos, equivalencia).",
        "anclas": {
            1: "Siempre usa `table`.",
            2: "Conoce `incremental`, pero no cómo se define qué es “nuevo”.",
            3: "Compara: *view* (sin almacenamiento, recalcula al consultar), *table* (recomputa todo), *incremental* (procesa lo nuevo con una condición y una llave única; riesgo con datos tardíos y cambios en el pasado; requiere un reproceso completo o una ventana) y *snapshot* para historial. Elige según volumen, frecuencia y costo.",
            4: "Además diseña la estrategia (`merge`, `delete+insert`, ventana de reproceso), prueba que el resultado incremental coincide con un `full-refresh` y observa el costo por modelo.",
        },
        "errores": [
            "Un modelo incremental sin llave única",
            "Ignorar los datos tardíos",
            "No ejecutar nunca un `full-refresh` de verificación",
        ],
        "repreguntas": [
            "¿Cómo defines qué filas son “nuevas”?",
            "¿Qué haces si cambia la lógica del modelo?",
            "¿Cómo compruebas que el incremental da lo mismo que el completo?",
        ],
    },
    {
        "id": "DBT-03", "area": "dbt", "tipo": "diseno", "proyectos": [4, 23],
        "es": "¿Qué pruebas pondrías en un proyecto de dbt y cuáles te parecerían exageradas? ¿Cómo evitas que las pruebas se vuelvan ruido?",
        "en": "Which tests would you put in a dbt project and which would you consider overkill? How do you keep the tests from turning into noise?",
        "intencion": "Evalúa el criterio al probar: proteger las decisiones que dependen de los datos, con severidad, dueño y acción ante una falla.",
        "anclas": {
            1: "Pone una prueba a todas las columnas.",
            2: "Conoce `unique` y `not_null`, pero no el criterio para elegir.",
            3: "Pruebas genéricas en llaves y relaciones (`unique`, `not_null`, `relationships`, valores aceptados), pruebas singulares para reglas de negocio, severidad (error vs. advertencia), frescura de las fuentes. Prioriza las que protegen decisiones y lo justifica.",
            4: "Además mide el tiempo y el costo de las pruebas, guarda los fallos para analizarlos, define dueños y acciones, y prueba la lógica de los modelos con datos de ejemplo.",
        },
        "errores": [
            "Pruebas sin dueño que siempre fallan",
            "No probar las llaves de las tablas de hechos",
            "Ignorar la frescura de las fuentes",
        ],
        "repreguntas": [
            "¿Qué haces cuando una prueba falla por datos que no controlas?",
            "¿Cómo evitas que el equipo ignore las advertencias?",
            "¿Qué prueba de negocio escribirías para los ingresos?",
        ],
    },
]
