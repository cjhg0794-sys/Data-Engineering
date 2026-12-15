# -*- coding: utf-8 -*-
"""Banco de preguntas · Calidad y gobierno de datos."""

BANCO = [
    {
        "id": "CAL-01", "area": "Calidad y gobierno", "tipo": "diseno", "proyectos": [4, 5, 17],
        "es": "¿Cómo defines y mides la calidad de datos en un pipeline: qué reglas usas, dónde las ejecutas y qué haces cuando fallan?",
        "en": "How do you define and measure data quality in a pipeline: which rules do you use, where do you run them, and what do you do when they fail?",
        "intencion": "Evalúa un enfoque de calidad con dueño y acción: dimensiones, puntos de control, severidad y registro de resultados.",
        "anclas": {
            1: "“Reviso que no haya nulos.”",
            2: "Lista dimensiones (completitud, unicidad), pero no dónde ejecutarlas ni qué hacer al fallar.",
            3: "Define reglas por dimensión (completitud, unicidad, validez, consistencia, frescura), las ejecuta en las fronteras del pipeline (entrada y después de transformar) y decide la acción según la severidad: bloquear, apartar en cuarentena o avisar. Guarda las tasas medidas.",
            4: "Además acuerda las reglas con el dueño del dato, vigila tendencias (no solo umbrales fijos), expone las métricas, evita falsos positivos y documenta qué hacer ante cada falla.",
        },
        "errores": [
            "Reglas sin dueño ni acción asociada",
            "Detener todo el pipeline por cualquier fallo",
            "No guardar el resultado de las validaciones",
        ],
        "repreguntas": [
            "¿Cuándo bloqueas el pipeline y cuándo solo avisas?",
            "¿Cómo evitas las alertas falsas?",
            "¿Quién decide el umbral?",
        ],
    },
    {
        "id": "CAL-02", "area": "Calidad y gobierno", "tipo": "escenario", "proyectos": [17],
        "es": "El equipo productor quiere renombrar una columna. ¿Cómo evitas que rompa a tus consumidores? ¿Qué es un cambio compatible y cuál no?",
        "en": "The producer team wants to rename a column. How do you prevent that from breaking your consumers? What is a compatible change and what isn't?",
        "intencion": "Evalúa la comprensión de los contratos de datos (*data contracts*), la compatibilidad de esquemas y el proceso de cambio entre equipos.",
        "anclas": {
            1: "Se entera cuando algo falla.",
            2: "Conoce el término *data contract*, pero no cómo se aplica.",
            3: "Explica el contrato (esquema, significado, SLA, dueño), la compatibilidad hacia atrás (agregar una columna opcional) frente a cambios que rompen (renombrar, borrar, cambiar el tipo), el aviso con versión, la validación a la entrada y una migración gradual con la columna vieja y la nueva.",
            4: "Además usa un registro de esquemas, identifica consumidores con el linaje, define un plan de deprecación con fechas y trata los cambios de significado (misma columna, distinto sentido) que ninguna validación técnica detecta.",
        },
        "errores": [
            "Pensar que solo cambia el nombre y no el significado",
            "No tener la lista de consumidores",
            "Cambiar sin un periodo de transición",
        ],
        "repreguntas": [
            "¿Cómo sabes quién consume esa columna?",
            "¿Qué haces si cambia el significado pero no el tipo?",
            "¿Cómo validarías esto automáticamente?",
        ],
    },
    {
        "id": "CAL-03", "area": "Calidad y gobierno", "tipo": "diseno", "proyectos": [18],
        "es": "Te piden compartir con analítica una tabla de clientes que contiene datos personales (PII). ¿Cómo lo haces cumpliendo con privacidad y manteniendo la utilidad del dato?",
        "en": "You're asked to share a customer table that contains personal data (PII) with the analytics team. How do you do it while respecting privacy and keeping the data useful?",
        "intencion": "Evalúa el manejo de datos sensibles: clasificación, mínimo privilegio, enmascaramiento, seudonimización y derecho al olvido.",
        "anclas": {
            1: "Comparte la tabla tal cual.",
            2: "Sabe que hay que ocultar datos, pero no cómo ni qué técnicas existen.",
            3: "Identifica y clasifica la PII; aplica mínimo privilegio y enmascaramiento o seguridad a nivel de fila y columna; comparte vistas o tablas derivadas sin PII (seudonimización con *hash* y sal gestionada); registra los accesos y define la retención. Sabe que seudonimizar no es anonimizar.",
            4: "Además diseña el derecho al olvido (borrado en todas las capas y copias), considera el riesgo de reidentificación al combinar columnas, usa cifrado con claves gestionadas y audita los accesos periódicamente.",
        },
        "errores": [
            "Creer que un hash simple anonimiza",
            "Borrar en la tabla principal y dejar copias",
            "No registrar quién accede a los datos",
        ],
        "repreguntas": [
            "¿Cómo atenderías una petición de borrado de un cliente?",
            "¿Qué diferencia hay entre seudonimizar y anonimizar?",
            "¿Cómo auditas quién vio esos datos?",
        ],
    },
]
