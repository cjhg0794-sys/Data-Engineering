# -*- coding: utf-8 -*-
"""Banco de preguntas · GenAI aplicada a datos (búsqueda semántica y RAG)."""

BANCO = [
    {
        "id": "GAI-01", "area": "GenAI", "tipo": "diseno", "proyectos": [22],
        "es": "Soporte quiere buscar por significado en 50 000 documentos que cambian cada semana. ¿Cómo diseñas el pipeline de la extracción al índice, qué guardas en cada paso, cómo lo mantienes fresco y qué dejas fuera del alcance?",
        "en": "Support wants semantic search across 50,000 documents that change every week. How do you design the pipeline from extraction to the index, what do you store at each step, how do you keep it fresh, and what do you leave out of scope?",
        "intencion": "Evalúa el diseño de punta a punta de un pipeline de datos no estructurados (extracción, chunking, embeddings, índice, metadatos y frescura) tratado como cualquier pipeline de datos: idempotente, observable y con costo conocido.",
        "anclas": {
            1: "“Subo los documentos a un modelo y le pregunto.”",
            2: "Menciona chunks y embeddings, pero no cómo se actualiza el índice ni cómo se mide su calidad.",
            3: "Extrae texto y metadatos, limpia y divide en chunks con un identificador estable por documento y por chunk, genera embeddings y los guarda en un índice vectorial junto con los metadatos (fuente, versión, permisos). Mantiene la frescura detectando cambios (hash o fecha) y reprocesando solo lo modificado, con ejecución idempotente y los documentos que no se pueden leer en cuarentena.",
            4: "Además define cómo medirá la calidad (preguntas con respuesta conocida), estima costo y tiempo de reindexado, respeta los permisos de cada documento en la búsqueda y deja claro qué queda fuera (generar respuestas, otros idiomas, tablas dentro de PDF).",
        },
        "errores": [
            "Reindexar todo en cada ejecución",
            "No guardar metadatos ni la versión del documento",
            "Ignorar los permisos de cada documento",
        ],
        "repreguntas": [
            "¿Cómo detectas qué documentos cambiaron?",
            "¿Qué haces con un PDF escaneado o con una tabla dentro del documento?",
            "¿Cómo evitas que la búsqueda muestre un documento que la persona no puede abrir?",
        ],
    },
    {
        "id": "GAI-02", "area": "GenAI", "tipo": "tradeoff", "proyectos": [22],
        "es": "Cambiaste el tamaño de los chunks y el modelo de embeddings, y tu equipo dice que “ahora responde mejor”. ¿Cómo compruebas que la recuperación mejoró de verdad y qué compensas entre calidad, latencia y costo?",
        "en": "You changed the chunk size and the embedding model, and your team says it “works better now”. How do you check that retrieval really improved, and what are you trading off between quality, latency and cost?",
        "intencion": "Evalúa si mide la recuperación con un conjunto de evaluación y métricas (hit rate@k, MRR), cambiando una variable a la vez, en lugar de juzgar por impresiones.",
        "anclas": {
            1: "“Probé unas preguntas y se veía mejor.”",
            2: "Quiere un conjunto de prueba, pero cambia varias cosas a la vez o no define una métrica.",
            3: "Arma un conjunto de preguntas con el documento correcto conocido, mide hit rate@k y MRR (o similares) para cada variante cambiando **una** variable a la vez, y compara también latencia, tamaño del índice y costo de embeddings. Decide con esos números.",
            4: "Además separa la evaluación de la recuperación de la de la generación, cuida que las preguntas de prueba se parezcan a las reales, analiza los fallos uno por uno y repite la evaluación cuando cambian los documentos o el modelo.",
        },
        "errores": [
            "Cambiar chunk y modelo a la vez",
            "Evaluar con preguntas fabricadas desde los mismos chunks que se prueban",
            "Decidir sin mirar costo ni latencia",
        ],
        "repreguntas": [
            "¿Qué métrica elegiste y por qué?",
            "¿Cuántas preguntas necesitas para fiarte del resultado?",
            "¿Qué haces si la métrica mejora pero el costo se duplica?",
        ],
    },
    {
        "id": "GAI-03", "area": "GenAI", "tipo": "escenario", "proyectos": [22],
        "es": "Un documento se actualiza, otro se elimina y descubres que el modelo de embeddings quedó obsoleto. ¿Cómo mantienes el índice correcto en cada caso y qué implica cambiar de modelo de embeddings?",
        "en": "One document is updated, another is deleted, and you find that the embedding model has become obsolete. How do you keep the index correct in each case, and what does changing the embedding model imply?",
        "intencion": "Evalúa si entiende el ciclo de vida del índice: actualizar y borrar por un identificador estable, y que cambiar de modelo obliga a reindexar todo porque los vectores de modelos distintos no son comparables.",
        "anclas": {
            1: "“Vuelvo a crear el índice completo.”",
            2: "Sabe actualizar un documento, pero no cómo borrar sus chunks viejos ni qué implica cambiar de modelo.",
            3: "Con identificadores estables por documento y por chunk: al actualizar borra los chunks viejos y escribe los nuevos (o compara hashes por chunk); al eliminar borra por el identificador del documento. Cambiar de modelo obliga a regenerar **todos** los vectores, porque no se pueden mezclar espacios vectoriales distintos: construye un índice nuevo en paralelo, lo compara con el conjunto de evaluación y cambia el tráfico cuando está listo.",
            4: "Además guarda en el índice la versión del modelo y del chunking, estima el costo y el tiempo de reindexar, hace borrados verificables (también por privacidad) y define cómo volver atrás si la versión nueva empeora.",
        },
        "errores": [
            "Dejar chunks huérfanos de versiones anteriores",
            "Mezclar vectores de dos modelos en el mismo índice",
            "Reemplazar el índice sin comparar antes la calidad",
        ],
        "repreguntas": [
            "¿Qué identificador usas para encontrar todos los chunks de un documento?",
            "¿Cómo haces el cambio sin dejar la búsqueda caída?",
            "¿Qué guardas para saber con qué versión se generó cada vector?",
        ],
    },
]
