# -*- coding: utf-8 -*-
"""Banco de preguntas · Streaming."""

BANCO = [
    {
        "id": "STR-01", "area": "Streaming", "tipo": "concepto", "proyectos": [11, 12, 15],
        "es": "Explícame las garantías de entrega *at-most-once*, *at-least-once* y *exactly-once* con un ejemplo. ¿Qué garantía ofrece de verdad tu pipeline y cómo la logras?",
        "en": "Explain the at-most-once, at-least-once and exactly-once delivery guarantees with an example. What guarantee does your pipeline really provide and how do you achieve it?",
        "intencion": "Evalúa si entiende que exactly-once es una propiedad de extremo a extremo que se construye (idempotencia, deduplicación), no un interruptor.",
        "anclas": {
            1: "Cree que *exactly-once* ocurre solo por usar una herramienta concreta.",
            2: "Define los términos, pero no sabe qué implican para duplicados o pérdidas.",
            3: "*At-least-once* puede duplicar; *at-most-once* puede perder; *exactly-once* exige cooperación de fuente, procesamiento y destino. En la práctica se logra un efecto equivalente con *at-least-once* más escritura idempotente o deduplicación por llave. Da un ejemplo propio (Firehose o Structured Streaming con checkpoint).",
            4: "Además discute dónde se rompen las garantías (reintentos del productor, reinicios sin checkpoint, escrituras no atómicas), cómo medir duplicados y el costo de deduplicar con estado.",
        },
        "errores": [
            "Confiar en “exactly-once” sin entender su alcance (suele valer solo dentro de un sistema)",
            "Deduplicar sin definir la llave ni la ventana",
            "No probar los reinicios",
        ],
        "repreguntas": [
            "¿Dónde puede entrar un duplicado en tu pipeline?",
            "¿Cómo lo detectarías en el destino?",
            "¿Qué pasa con el estado de la deduplicación si la ventana es muy larga?",
        ],
    },
    {
        "id": "STR-02", "area": "Streaming", "tipo": "escenario", "proyectos": [12],
        "es": "En un conteo por ventanas de 5 minutos, algunos eventos llegan con 20 minutos de retraso. ¿Qué hace un *watermark*, qué compromisos implica y cómo decides su valor?",
        "en": "In a count over 5-minute windows, some events arrive 20 minutes late. What does a watermark do, what trade-offs does it involve and how do you decide its value?",
        "intencion": "Evalúa la comprensión del tiempo en streaming: tiempo del evento, estado, latencia y completitud.",
        "anclas": {
            1: "No sabe qué es un *watermark*.",
            2: "Dice que “descarta datos tardíos”, pero no lo relaciona con el estado ni con la latencia.",
            3: "Distingue *event time* de *processing time*. El watermark define hasta qué retraso se esperan eventos para cerrar ventanas y liberar estado; es un compromiso entre completitud, latencia y memoria. Lo elige midiendo el retraso real y corrige lo que llega más tarde con un proceso por lotes.",
            4: "Además discute los modos de salida (*append*, *update*, *complete*), correcciones tardías con reproceso, métricas del retraso y cómo probar con datos desordenados.",
        },
        "errores": [
            "Confundir el tiempo del evento con el tiempo de procesamiento",
            "Fijar un watermark arbitrario sin medir",
            "Ignorar el crecimiento del estado",
        ],
        "repreguntas": [
            "¿Qué pasa con un evento que llega después del watermark?",
            "¿Cómo medirías el retraso típico de tus eventos?",
            "¿Cómo corriges después los resultados?",
        ],
    },
    {
        "id": "STR-03", "area": "Streaming", "tipo": "tradeoff", "proyectos": [11, 13],
        "es": "Compara Kinesis Data Streams, Firehose y colas como SQS para mover eventos hacia S3. ¿Cuándo usas cada uno?",
        "en": "Compare Kinesis Data Streams, Firehose and queues like SQS for moving events into S3. When do you use each one?",
        "intencion": "Evalúa el criterio para elegir transporte de eventos: orden, reproceso (*replay*), varios consumidores y carga operativa.",
        "anclas": {
            1: "Piensa que son lo mismo.",
            2: "Sabe que Firehose entrega a S3, pero no lo compara con Streams ni con SQS.",
            3: "Streams: flujo ordenado por partición, con retención y varios consumidores (permite reproceso). Firehose: entrega administrada con *buffer* hacia S3, poca operación y latencia por el buffer. SQS: cola para desacoplar tareas, sin reproceso ni orden global. Elige según necesidad de reproceso, consumidores y operación.",
            4: "Además discute el modo de capacidad y su costo (bajo demanda o aprovisionado), el escalado por *shards*, el orden por llave, el formato de salida (Parquet) y sus consecuencias (archivos pequeños) y el manejo de errores (DLQ, prefijo de errores).",
        },
        "errores": [
            "Usar SQS cuando se necesita reprocesar eventos",
            "Dejar que Firehose escriba muchísimos archivos diminutos",
            "Elegir una llave de partición que crea puntos calientes",
        ],
        "repreguntas": [
            "¿Cómo reprocesas los últimos dos días de eventos?",
            "¿Qué problema causan los archivos diminutos?",
            "¿Cómo eliges la llave de partición?",
        ],
    },
]
