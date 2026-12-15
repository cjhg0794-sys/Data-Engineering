# -*- coding: utf-8 -*-
"""Banco de preguntas · Conducta y comunicación."""

BANCO = [
    {
        "id": "CON-01", "area": "Conducta y comunicación", "tipo": "conducta", "proyectos": [16, 25],
        "es": "Cuéntame de un error que cometiste en un proyecto de datos (o en este programa). ¿Qué pasó, cómo lo detectaste y qué cambiaste después?",
        "en": "Tell me about a mistake you made in a data project (or in this program). What happened, how did you detect it, and what did you change afterwards?",
        "intencion": "Evalúa la madurez profesional: asumir responsabilidad, analizar la causa raíz y convertir el error en un cambio concreto del proceso.",
        "anclas": {
            1: "No recuerda ninguno o culpa a otras personas.",
            2: "Cuenta el error, pero no lo que aprendió.",
            3: "Estructura clara (contexto, error, impacto, causa raíz, acción y aprendizaje), asume la responsabilidad sin dramatizar y señala un cambio concreto (una prueba, una alerta, un proceso).",
            4: "Además muestra que la prevención fue sistemática (postmortem sin culpables, cambios de proceso), midió el resultado y lo conecta con las prácticas del equipo.",
        },
        "errores": [
            "Elegir un error trivial",
            "Culpar a la herramienta o a otra persona",
            "Terminar sin un cambio concreto posterior",
        ],
        "repreguntas": [
            "¿Cómo te enteraste del error?",
            "¿Qué prueba o alerta lo habría evitado?",
            "¿Qué harías distinto hoy?",
        ],
    },
    {
        "id": "CON-02", "area": "Conducta y comunicación", "tipo": "escenario", "proyectos": [25],
        "es": "Una persona de negocio te pide “un dashboard con los datos de ventas” y poco más. ¿Cómo manejas una petición ambigua?",
        "en": "A business stakeholder asks you for “a dashboard with the sales data” and little else. How do you handle an ambiguous request?",
        "intencion": "Evalúa la capacidad de levantar requisitos: preguntar por la decisión, acordar definiciones y entregar un primer incremento.",
        "anclas": {
            1: "Empieza a construir con lo que entendió.",
            2: "Hace preguntas, pero sin estructura.",
            3: "Pregunta por la decisión que se tomará, define las métricas y su significado, el grano, la frecuencia, la fuente de verdad y los criterios de aceptación; propone un primer incremento y confirma por escrito.",
            4: "Además negocia alcance y plazos con trade-offs claros (costo, latencia, calidad), anticipa los riesgos de los datos y comunica los supuestos en lenguaje de negocio.",
        },
        "errores": [
            "Aceptar la petición sin definir qué sería un éxito",
            "Usar jerga técnica con el negocio",
            "No confirmar las definiciones",
        ],
        "repreguntas": [
            "¿Qué tres preguntas harías primero?",
            "¿Cómo defines “ventas” si hay devoluciones?",
            "¿Qué entregarías en la primera semana?",
        ],
    },
    {
        "id": "CON-03", "area": "Conducta y comunicación", "tipo": "conducta", "proyectos": [15, 16],
        "es": "Explícale a una persona de finanzas, sin jerga, por qué los números del dashboard de ayer cambiaron hoy. ¿Cómo lo dirías?",
        "en": "Explain to someone in finance, without jargon, why yesterday's dashboard numbers changed today. How would you put it?",
        "intencion": "Evalúa la comunicación con personas no técnicas: explicar el efecto (no la herramienta), dar certeza sobre qué cifras son firmes y proponer una mejora.",
        "anclas": {
            1: "Usa jerga o dice “fue un bug”.",
            2: "Explica la causa, pero sin un ejemplo ni qué hacer con ella.",
            3: "Explica con una analogía o un ejemplo sencillo (datos tardíos, correcciones), indica qué cifras son definitivas y cuáles provisionales, cuándo se cierran y qué decisión puede tomar con ellas hoy.",
            4: "Además propone cambiar el proceso (marcas de “provisional”, cortes de cierre, avisos), mide cuántas veces cambian las cifras y adapta el mensaje al nivel de detalle que necesita esa persona.",
        },
        "errores": [
            "Hablar de la herramienta en lugar del efecto en el negocio",
            "No ofrecer una solución",
            "Culpar al sistema",
        ],
        "repreguntas": [
            "¿Cómo lo dirías en dos frases?",
            "¿Cómo evitas que vuelva a sorprender?",
            "¿Qué número pueden usar con seguridad?",
        ],
    },
]
