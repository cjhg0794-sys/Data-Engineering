# -*- coding: utf-8 -*-
"""Banco de preguntas · Costos (FinOps)."""

BANCO = [
    {
        "id": "COS-01", "area": "Costos", "tipo": "escenario", "proyectos": [19],
        "es": "Te dicen que la factura de datos subió mucho este mes y que hay que recortarla a la mitad sin perder el SLA. ¿Por dónde empiezas?",
        "en": "You're told the data bill jumped this month and it must be cut in half without losing the SLA. Where do you start?",
        "intencion": "Evalúa el método FinOps: atribuir el costo, concentrarse en lo que más pesa, probar palancas y verificar el ahorro sin afectar el servicio.",
        "anclas": {
            1: "Apagaría cosas al azar.",
            2: "Mira la factura total, pero no sabe atribuirla.",
            3: "Primero atribuye: costo por servicio, proyecto y equipo (etiquetas, Cost Explorer, historial de consultas). Identifica los pocos elementos que concentran el gasto, prueba palancas (tamaño y suspensión automática, formato y particionado, retención, programación) y mide el ahorro sin afectar el SLA.",
            4: "Además distingue gasto variable de comprometido (capacidad reservada), propone controles preventivos (presupuestos, límites, monitores de recursos), comunica los trade-offs a los dueños y verifica después.",
        },
        "errores": [
            "Recortar sin medir el impacto en el SLA",
            "No etiquetar los recursos",
            "Optimizar lo pequeño mientras lo grande sigue igual",
        ],
        "repreguntas": [
            "¿Cómo atribuyes el costo de recursos compartidos?",
            "¿Qué controla un presupuesto y qué no?",
            "¿Cómo demuestras que el ahorro es real?",
        ],
    },
    {
        "id": "COS-02", "area": "Costos", "tipo": "tradeoff", "proyectos": [9],
        "es": "Tienes el mismo problema y cuatro motores posibles (Athena, Snowflake, Databricks SQL, DuckDB). ¿Cómo compararías costo, tiempo y esfuerzo de forma justa y qué concluirías?",
        "en": "You have the same problem and four possible engines (Athena, Snowflake, Databricks SQL, DuckDB). How would you compare cost, time and effort fairly, and what would you conclude?",
        "intencion": "Evalúa el rigor al comparar tecnologías: mismas consultas y datos, cachés controlados, mediciones repetidas y costos que no están en la factura.",
        "anclas": {
            1: "Elige el que más conoce.",
            2: "Compara solo la velocidad.",
            3: "Define las mismas consultas y los mismos datos, mide tiempo, datos escaneados o cómputo usado, costo estimado y esfuerzo de mantenimiento; controla las cachés, repite las ejecuciones y reporta los límites. Elige según volumen, concurrencia, gobierno y habilidades del equipo.",
            4: "Además considera el costo de operar y de migrar, el riesgo de dependencia de un proveedor (*vendor lock-in*), los formatos abiertos que facilitan cambiar y cómo cambiaría la respuesta con mucho más volumen.",
        },
        "errores": [
            "Comparar con cachés en estados distintos",
            "Ignorar el costo humano de operar cada opción",
            "Concluir con una sola ejecución",
        ],
        "repreguntas": [
            "¿Cómo controlas el caché para que la comparación sea justa?",
            "¿Qué cambiaría con mucha más concurrencia?",
            "¿Qué formato facilitaría cambiar de motor después?",
        ],
    },
    {
        "id": "COS-03", "area": "Costos", "tipo": "diseno", "proyectos": [1, 19],
        "es": "Antes de lanzar un pipeline a producción, ¿cómo estimas su costo mensual y qué controles pones para que no te sorprenda una factura?",
        "en": "Before launching a pipeline to production, how do you estimate its monthly cost and what controls do you put in place so a bill doesn't surprise you?",
        "intencion": "Evalúa la costumbre de estimar con mediciones, poner límites y asignar responsables, incluyendo costos poco visibles.",
        "anclas": {
            1: "Se entera cuando llega la factura.",
            2: "Usa la calculadora de precios, pero sin medir con datos reales.",
            3: "Estima con mediciones (volumen por frecuencia por precio unitario de cada servicio), crea presupuestos con alertas, limita consultas y cómputo (límites de escaneo, monitores de recursos), etiqueta y define un responsable; incluye el costo de retener y de borrar datos.",
            4: "Además hace un análisis de sensibilidad (¿y si el volumen se multiplica?), identifica costos ocultos (transferencia, solicitudes, versiones o snapshots almacenados) y revisa los números periódicamente.",
        },
        "errores": [
            "No contar solicitudes y transferencia entre regiones",
            "Presupuestos sin alertas ni dueño",
            "Recursos olvidados sin fecha de eliminación",
        ],
        "repreguntas": [
            "¿Qué costo oculto te ha sorprendido, o podría sorprenderte?",
            "¿Cómo te enteras a mitad de mes y no al final?",
            "¿Quién es dueño del recurso cuando termina el proyecto?",
        ],
    },
]
