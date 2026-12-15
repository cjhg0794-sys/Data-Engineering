# -*- coding: utf-8 -*-
"""Banco de preguntas · Diseño de pipelines."""

BANCO = [
    {
        "id": "PIP-01", "area": "Diseño de pipelines", "tipo": "diseno", "proyectos": [5, 7, 10],
        "es": "Te piden traer los pedidos de una base operativa a un data warehouse todos los días. ¿Qué preguntas haces antes de diseñar y cómo decides entre carga completa, incremental o CDC?",
        "en": "You're asked to bring orders from an operational database into a data warehouse every day. What questions do you ask before designing, and how do you choose between full load, incremental load and CDC?",
        "intencion": "Evalúa el análisis de requisitos y la elección de una estrategia de carga con sus riesgos (borrados, columnas de modificación poco fiables, impacto en el origen).",
        "anclas": {
            1: "Copia toda la tabla cada día sin hacer preguntas.",
            2: "Nombra incremental y CDC, pero no sus condiciones ni sus riesgos.",
            3: "Pregunta volumen, frescura, si hay una columna de modificación confiable, borrados, impacto sobre el origen y quién consume. Compara carga completa (simple y robusta, cara con volumen), incremental por marca de tiempo (barata, pierde borrados y ediciones sin marca) y CDC por log (captura todo, más piezas que operar).",
            4: "Además propone reconciliación periódica (conteos o sumas), tratamiento de borrados (*soft delete*), escritura idempotente con `MERGE` y cómo cambiar de estrategia sin perder historia.",
        },
        "errores": [
            "Confiar en una columna `updated_at` sin comprobar que siempre se actualiza",
            "No considerar los borrados",
            "Cargas que sobrecargan la base operativa",
        ],
        "repreguntas": [
            "¿Cómo manejas los borrados en una carga incremental?",
            "¿Cómo compruebas que origen y destino cuadran?",
            "¿Qué harías si la columna de modificación no siempre se actualiza?",
        ],
    },
    {
        "id": "PIP-02", "area": "Diseño de pipelines", "tipo": "escenario", "proyectos": [7, 15],
        "es": "Tu pipeline diario corre a las 2 a.m., pero algunos registros del día anterior llegan hasta dos días después. ¿Cómo lo diseñas para que los números sean correctos y estables?",
        "en": "Your daily pipeline runs at 2 a.m., but some records from the previous day arrive up to two days later. How do you design it so the numbers are correct and stable?",
        "intencion": "Evalúa el manejo de datos tardíos: tiempo del evento vs. tiempo de procesamiento, ventana de reproceso, idempotencia y comunicación de cifras provisionales.",
        "anclas": {
            1: "Ignora los registros tardíos.",
            2: "Reprocesa todo cada día sin pensar en el costo.",
            3: "Distingue *event time* de *processing time*, define una ventana de reproceso (reabrir los últimos días), escribe por partición de forma idempotente y avisa que las cifras recientes pueden cambiar.",
            4: "Además marca la completitud de cada día, congela cifras para informes oficiales (snapshots), mide el volumen de datos tardíos para ajustar la ventana y alerta si aumenta.",
        },
        "errores": [
            "Particionar por fecha de carga cuando se necesita la fecha del evento",
            "Reprocesar sin idempotencia",
            "No avisar a los consumidores de que las cifras son provisionales",
        ],
        "repreguntas": [
            "¿Cuántos días reabrirías y cómo decides ese número?",
            "¿Qué le dices a finanzas, que necesita cifras cerradas?",
            "¿Cómo lo harías barato?",
        ],
    },
    {
        "id": "PIP-03", "area": "Diseño de pipelines", "tipo": "tradeoff", "proyectos": [11, 15],
        "es": "El negocio dice que quiere los datos “en tiempo real”. ¿Cómo manejas esa petición? ¿Qué preguntas haces y qué opciones propones?",
        "en": "The business says it wants the data “in real time”. How do you handle that request? What questions do you ask and what options do you propose?",
        "intencion": "Evalúa si cuestiona el requisito antes de construir y compara batch, micro-batch y streaming por valor, costo y complejidad operativa.",
        "anclas": {
            1: "Propone streaming directamente.",
            2: "Sabe que hay lote y streaming, pero no sabe qué preguntar.",
            3: "Pregunta qué decisión se toma con el dato y qué latencia es aceptable. Compara lote frecuente, micro-batch y streaming en complejidad, costo y garantías (orden, duplicados, tardíos). Propone la solución mínima que cumple y cómo evolucionarla.",
            4: "Además contrasta costo permanente vs. por ejecución, define SLAs de frescura, plantea una arquitectura híbrida (streaming para la métrica provisional y lote para corregir) y describe la dificultad de operar 24/7.",
        },
        "errores": [
            "Aceptar “tiempo real” sin una definición medible",
            "Subestimar la complejidad operativa del streaming",
            "No planear correcciones ni reprocesos",
        ],
        "repreguntas": [
            "¿Qué significa “tiempo real” para ese equipo: segundos o minutos?",
            "¿Cómo corriges un error de hace tres horas en un stream?",
            "¿Cuál es el costo de dejar algo encendido todo el día?",
        ],
    },
    {
        "id": "PIP-04", "area": "Diseño de pipelines", "tipo": "diseno", "proyectos": [5, 10, 25],
        "es": "Diseña, hablando en voz alta, un pipeline de punta a punta que ingiera tres fuentes distintas (una API, archivos de un socio y una base operativa) hacia un lakehouse, con calidad, orquestación y monitoreo. ¿Por dónde empiezas?",
        "en": "Design out loud an end-to-end pipeline that ingests three different sources (an API, partner files and an operational database) into a lakehouse, with quality checks, orchestration and monitoring. Where do you start?",
        "intencion": "Evalúa el razonamiento de arquitectura de punta a punta: requisitos primero, capas, contratos, operación y un primer incremento entregable.",
        "anclas": {
            1: "Enumera herramientas sin orden.",
            2: "Dibuja capas, pero no menciona requisitos, fallas ni operación.",
            3: "Empieza por requisitos y consumidores; define capas (raw, curated, serving), validaciones en cada frontera, orquestación con dependencias, idempotencia, monitoreo y seguridad; justifica cada elección y nombra al menos una alternativa.",
            4: "Además prioriza qué construiría primero (un *vertical slice*), estima costos y riesgos, define SLAs y SLOs, un plan de pruebas y de reprocesamiento, y qué documentaría (ADR).",
        },
        "errores": [
            "Elegir herramientas antes de entender los requisitos",
            "Ignorar la operación y las fallas",
            "Diseñar sin un primer incremento entregable",
        ],
        "repreguntas": [
            "¿Qué construirías primero y por qué?",
            "¿Cuál de las tres fuentes es la más riesgosa?",
            "¿Cómo sabrás que el pipeline está sano?",
        ],
    },
]
