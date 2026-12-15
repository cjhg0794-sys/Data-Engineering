# -*- coding: utf-8 -*-
"""Banco de preguntas · AWS."""

BANCO = [
    {
        "id": "AWS-01", "area": "AWS", "tipo": "diseno", "proyectos": [1, 9, 24],
        "es": "Un socio te enviará archivos todos los días y el equipo quiere consultarlos con SQL, de forma barata y segura. Dibuja la arquitectura en voz alta: ¿qué servicios de AWS usas y por qué?",
        "en": "A partner will send you files every day and the team wants to query them with SQL, cheaply and securely. Sketch the architecture out loud: which AWS services do you use and why?",
        "intencion": "Evalúa el diseño de un lago pequeño con criterio: capas, seguridad, catálogo, formato y control de costo, justificando cada pieza.",
        "anclas": {
            1: "Nombra servicios sueltos sin conectarlos.",
            2: "S3 + Athena, sin hablar de permisos, formato, particionado ni costo.",
            3: "S3 con capas (raw/curated), cifrado y bloqueo de acceso público; catálogo con Glue; Athena con *workgroup* y límite de escaneo; Parquet particionado; rol de mínimo privilegio para la ingesta. Explica por qué cada pieza.",
            4: "Además discute alternativas (warehouse en vez de Athena), formato de tabla (Iceberg), ciclo de vida, cuentas separadas, observabilidad y qué cambiaría con 100 veces más datos, con una estimación de costo.",
        },
        "errores": [
            "Dejar el bucket sin controles de acceso",
            "Consultar CSV sin particionar ni comprimir",
            "No poner límites de costo a las consultas",
        ],
        "repreguntas": [
            "¿Qué pasa si el socio sube el mismo archivo dos veces?",
            "¿Cómo das acceso de solo lectura a un analista?",
            "¿Qué medirías para saber si es barato?",
        ],
    },
    {
        "id": "AWS-02", "area": "AWS", "tipo": "concepto", "proyectos": [0, 1, 18, 24],
        "es": "Explícame cómo das acceso a un script, a un analista y a otra cuenta de AWS a tus datos sin compartir llaves. ¿Qué diferencia hay entre un usuario, un rol y una política?",
        "en": "Explain how you give a script, an analyst and another AWS account access to your data without sharing keys. What's the difference between a user, a role and a policy?",
        "intencion": "Mide el entendimiento real de IAM: identidades, permisos, credenciales temporales y acceso entre cuentas, con mínimo privilegio.",
        "anclas": {
            1: "Confunde usuario, rol y política, o sugiere compartir llaves.",
            2: "Distingue los tres conceptos, pero no explica los roles ni las credenciales temporales.",
            3: "La política define permisos; el rol es una identidad que se asume con credenciales temporales; SSO/Identity Center evita llaves de larga duración. El acceso entre cuentas combina una *trust policy* y permisos. Aplica *least privilege*.",
            4: "Además distingue políticas de identidad, de recurso y límites de permisos, explica cómo depurar un `AccessDenied` (un `Deny` explícito, condiciones, políticas de la organización) y cómo auditar con CloudTrail o Access Analyzer.",
        },
        "errores": [
            "Dar `AdministratorAccess` “para que funcione”",
            "Crear un usuario con llaves para algo que puede usar un rol",
            "No saber leer un mensaje de `AccessDenied`",
        ],
        "repreguntas": [
            "¿Cómo depuras un `AccessDenied`?",
            "¿Qué es una trust policy?",
            "¿Cómo darías acceso temporal a una persona externa?",
        ],
    },
    {
        "id": "AWS-03", "area": "AWS", "tipo": "tradeoff", "proyectos": [11, 13, 21],
        "es": "Cada vez que llega un archivo a S3 hay que procesarlo. ¿Qué formas de dispararlo conoces (notificación directa a Lambda, EventBridge, SQS delante de Lambda, un orquestador) y cuándo eliges cada una?",
        "en": "Every time a file lands in S3 it has to be processed. What ways of triggering that do you know (direct Lambda notification, EventBridge, SQS in front of Lambda, an orchestrator) and when do you choose each?",
        "intencion": "Evalúa el diseño dirigido por eventos y su relación con la idempotencia, el desacople, los picos de carga y los reintentos.",
        "anclas": {
            1: "Conoce una sola forma y no sabe por qué.",
            2: "Nombra Lambda y SQS, pero no compara fallos, reintentos ni escala.",
            3: "Compara: notificación directa a Lambda (simple, pocas perillas), EventBridge o SQS delante de Lambda (desacople, *buffer*, DLQ, control de concurrencia) y un orquestador cuando hay dependencias. Relaciona con idempotencia porque los eventos pueden repetirse.",
            4: "Además discute límites de Lambda (tiempo, memoria, concurrencia), picos y *backpressure* con SQS, DLQ y reproceso de mensajes, el costo por invocación frente a un proceso siempre encendido y pruebas con eventos duplicados.",
        },
        "errores": [
            "Asumir que el evento llega exactamente una vez",
            "Poner trabajos largos en Lambda sin considerar su límite de tiempo",
            "No configurar una *dead-letter queue*",
        ],
        "repreguntas": [
            "¿Qué pasa si el mismo evento llega dos veces?",
            "¿Cómo reprocesas los mensajes que fallaron?",
            "¿Qué haces si de pronto llegan miles de archivos a la vez?",
        ],
    },
    {
        "id": "AWS-04", "area": "AWS", "tipo": "depuracion", "proyectos": [1, 14],
        "es": "Subiste a S3 los archivos de hoy, pero la consulta en Athena no muestra datos de hoy. ¿Qué revisas, en qué orden, y cómo lo resuelves para que no vuelva a pasar?",
        "en": "You uploaded today's files to S3 but the Athena query doesn't show today's data. What do you check, in what order, and how do you fix it so it doesn't happen again?",
        "intencion": "Evalúa el diagnóstico de una tabla particionada (catálogo vs. S3) y la comparación de formas de mantener las particiones.",
        "anclas": {
            1: "Vuelve a subir los archivos.",
            2: "Sospecha de permisos o del archivo, pero no de la partición no registrada.",
            3: "Revisa en orden: objetos en el prefijo esperado, partición registrada en el catálogo (`SHOW PARTITIONS`, `MSCK REPAIR TABLE` o `ADD PARTITION`), tipos de columna, filtros y zona horaria de la consulta, y permisos. Propone automatizar el registro, usar *partition projection* o pasar a Iceberg.",
            4: "Además crea una verificación (objetos en S3 vs. filas consultables) con alerta si hoy no tiene partición, compara el costo y la complejidad de cada alternativa y explica los límites de tener muchísimas particiones.",
        },
        "errores": [
            "Usar un crawler sin revisar el esquema que infiere",
            "Olvidar registrar la partición nueva y concluir que “no hay datos”",
            "Particionar por columnas de cardinalidad muy alta",
        ],
        "repreguntas": [
            "¿Cómo te enteras de que falta una partición sin que lo reporte un usuario?",
            "¿Qué pasa con la planificación de las consultas cuando hay muchísimas particiones?",
            "¿Cuándo preferirías Iceberg a este enfoque?",
        ],
    },
]
