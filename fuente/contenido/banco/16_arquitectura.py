# -*- coding: utf-8 -*-
"""Banco de preguntas · Arquitectura cloud."""

BANCO = [
    {
        "id": "ARQ-01", "area": "Arquitectura cloud", "tipo": "diseno", "proyectos": [24, 25],
        "es": "Te piden proponer una arquitectura de datos para una empresa pequeña que empieza con pocos datos pero espera crecer. ¿Qué preguntas haces y cómo equilibras simplicidad con crecimiento?",
        "en": "You're asked to propose a data architecture for a small company that starts with little data but expects to grow. What questions do you ask and how do you balance simplicity with growth?",
        "intencion": "Evalúa el criterio de arquitectura: requisitos primero, la solución más simple que cumple, puntos de evolución y decisiones documentadas.",
        "anclas": {
            1: "Propone una arquitectura enorme.",
            2: "Propone una arquitectura razonable, pero sin partir de los requisitos.",
            3: "Pregunta por volumen, latencia, usuarios, presupuesto, cumplimiento y habilidades del equipo. Propone la solución más simple que cumple (formatos abiertos, servicios administrados), identifica los puntos de crecimiento y qué dejaría para después. Documenta decisiones y trade-offs (ADR).",
            4: "Además estima costos y riesgos, define métricas para decidir cuándo evolucionar, evita un *vendor lock-in* innecesario y plantea fases que entreguen valor.",
        },
        "errores": [
            "Sobre-ingeniería desde el primer día",
            "Ignorar las habilidades del equipo",
            "No definir criterios para evolucionar la arquitectura",
        ],
        "repreguntas": [
            "¿Qué dejarías fuera por ahora?",
            "¿Qué señal te haría evolucionar la arquitectura?",
            "¿Qué decisión es la más cara de revertir?",
        ],
    },
    {
        "id": "ARQ-02", "area": "Arquitectura cloud", "tipo": "concepto", "proyectos": [24],
        "es": "¿Qué estructura de cuentas, redes y permisos usarías para separar desarrollo y producción de una plataforma de datos en AWS? ¿Qué principios del Well-Architected Framework aplicas?",
        "en": "What account, network and permission structure would you use to separate development and production for a data platform on AWS? Which Well-Architected Framework principles do you apply?",
        "intencion": "Evalúa los fundamentos de una landing zone para datos: aislamiento por cuentas, identidad centralizada, cifrado, auditoría y recuperación.",
        "anclas": {
            1: "Todo en una sola cuenta.",
            2: "Separa entornos, pero no explica permisos ni facturación.",
            3: "Cuentas separadas por entorno, identidad centralizada con SSO y roles, redes privadas donde hacen falta (endpoints hacia S3), cifrado con claves gestionadas, registro de auditoría centralizado y etiquetas. Explica pilares como seguridad, confiabilidad, costo y excelencia operativa.",
            4: "Además discute guardarraíles a nivel de organización, gobierno entre cuentas, recuperación ante desastres (RPO y RTO) y el trade-off entre aislamiento y complejidad.",
        },
        "errores": [
            "Un único rol administrador para todas las personas",
            "Ignorar la red al hablar de seguridad",
            "No tener un plan de recuperación",
        ],
        "repreguntas": [
            "¿Cómo accede una analista a producción sin llaves?",
            "¿Qué RPO y RTO propones y por qué?",
            "¿Qué control impide crear recursos en regiones no autorizadas?",
        ],
    },
    {
        "id": "ARQ-03", "area": "Arquitectura cloud", "tipo": "tradeoff", "proyectos": [9, 10, 24],
        "es": "Tu lago de datos está en S3 y una unidad de negocio quiere usar Snowflake mientras otra quiere Databricks sobre los mismos datos. ¿Cómo lo diseñas para evitar copias y conflictos de gobierno?",
        "en": "Your data lake is in S3, and one business unit wants to use Snowflake while another wants Databricks on the same data. How do you design it to avoid copies and governance conflicts?",
        "intencion": "Evalúa el razonamiento multi-plataforma: formatos abiertos, catálogos, propiedad de la escritura, permisos y cuándo copiar es mejor.",
        "anclas": {
            1: "Copia los datos a cada plataforma.",
            2: "Habla de compartir, pero sin mencionar formato ni gobierno.",
            3: "Propone un formato abierto (Iceberg o Delta, según el soporte de cada motor) en S3 con un catálogo común o catálogos sincronizados, define quién es dueño de la escritura, da acceso con roles (sin llaves) y evalúa cuándo copiar es preferible (rendimiento, aislamiento, costo).",
            4: "Además discute la consistencia entre catálogos, los permisos duplicados, los costos de lectura entre plataformas, las versiones de formato que soporta cada motor y cómo probar la interoperabilidad.",
        },
        "errores": [
            "Duplicar datos sin un responsable",
            "Asumir que todos los motores soportan igual cada formato",
            "Tener un gobierno distinto en cada plataforma",
        ],
        "repreguntas": [
            "¿Quién puede escribir en la tabla?",
            "¿Qué pasa con los permisos en cada motor?",
            "¿Cómo pruebas que ambos leen lo mismo?",
        ],
    },
]
