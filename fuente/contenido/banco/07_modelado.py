# -*- coding: utf-8 -*-
"""Banco de preguntas · Modelado de datos."""

BANCO = [
    {
        "id": "MOD-01", "area": "Modelado", "tipo": "diseno", "proyectos": [2, 8],
        "es": "Te dan las tablas de un e-commerce (pedidos, clientes, productos, pagos). ¿Cómo diseñas un modelo dimensional para análisis? ¿Cómo defines el grano y qué es hecho y qué es dimensión?",
        "en": "You're given the tables of an e-commerce system (orders, customers, products, payments). How do you design a dimensional model for analytics? How do you define the grain, and what is a fact versus a dimension?",
        "intencion": "Evalúa el método de modelado dimensional: proceso de negocio, grano, hechos y dimensiones, llaves y trade-offs.",
        "anclas": {
            1: "Hace una sola tabla ancha con todo, sin decidir el grano.",
            2: "Menciona estrella, hechos y dimensiones, pero no define el grano ni las llaves.",
            3: "Parte del proceso de negocio y del grano (por ejemplo, una línea de pedido); tabla de hechos con medidas aditivas y llaves hacia dimensiones descriptivas con llaves sustitutas; explica qué preguntas del negocio responde y compara estrella con copo de nieve.",
            4: "Además trata medidas semiaditivas o no aditivas, dimensiones conformadas y degeneradas, hechos sin medidas, el rendimiento (joins vs. tabla ancha) y cómo evolucionaría el modelo.",
        },
        "errores": [
            "Mezclar granos distintos en una sola tabla de hechos",
            "No usar llaves sustitutas y depender de las llaves de negocio",
            "Normalizar de más un modelo pensado para análisis",
        ],
        "repreguntas": [
            "¿Cuál es el grano de tu tabla de hechos?",
            "¿Dónde pones un descuento aplicado a nivel de pedido y no de línea?",
            "¿Cuándo preferirías una tabla ancha?",
        ],
    },
    {
        "id": "MOD-02", "area": "Modelado", "tipo": "escenario", "proyectos": [7, 10],
        "es": "Un cliente cambia de ciudad y ventas quiere ver cada pedido con la ciudad que tenía en ese momento. ¿Cómo lo modelas y lo cargas? ¿Qué alternativas hay?",
        "en": "A customer moves to a different city and sales wants to see each order with the city the customer had at that time. How do you model and load that? What alternatives are there?",
        "intencion": "Evalúa el manejo de historia en dimensiones (*slowly changing dimensions*), su carga y los casos borde.",
        "anclas": {
            1: "Sobrescribe la ciudad.",
            2: "Conoce el nombre SCD Type 2, pero no explica las fechas de vigencia ni cómo se carga.",
            3: "Explica Type 1 (sobrescribir), Type 2 (una fila nueva con vigencia `valid_from`, `valid_to` e indicador de actual) y Type 3 (columna anterior). Elige Type 2 aquí; describe la carga con `MERGE` y cómo unir los hechos con la versión vigente a la fecha del pedido.",
            4: "Además trata los cambios tardíos (*late-arriving*), los solapes de vigencia, el costo de unir por rangos de fecha, los snapshots como alternativa y cómo probar que no hay huecos ni solapes.",
        },
        "errores": [
            "Dejar vigencias que se solapan",
            "Unir con la versión actual en lugar de la vigente en ese momento",
            "No manejar cambios que llegan tarde",
        ],
        "repreguntas": [
            "¿Cómo detectas huecos o solapes entre versiones?",
            "¿Qué haces si el cambio llega con una semana de retraso?",
            "¿Cuándo bastaría un snapshot diario?",
        ],
    },
    {
        "id": "MOD-03", "area": "Modelado", "tipo": "tradeoff", "proyectos": [8, 9, 10],
        "es": "¿Cuándo prefieres un modelo estrella, una tabla ancha (*one big table*) o datos normalizados en la capa de consumo, y qué ejemplo darías de cada caso?",
        "en": "When do you prefer a star schema, a wide table (one big table), or normalized data in the consumption layer, and what example would you give for each case?",
        "intencion": "Evalúa el criterio de modelado según consumidores, rendimiento y mantenimiento, sin dogmas.",
        "anclas": {
            1: "“Siempre estrella.”",
            2: "Conoce los nombres, pero no las condiciones para elegir.",
            3: "Estrella: consumo variado, dimensiones reutilizables y gobierno. Tabla ancha: un caso de uso concreto y rendimiento de BI, a cambio de duplicación y rigidez. Normalizado: capas operativas o de integración. Explica el costo de mantenimiento y la consistencia.",
            4: "Además considera el motor (el almacenamiento columnar tolera tablas anchas), la capa semántica, el costo de recalcular y cómo migrar de un modelo a otro sin romper reportes.",
        },
        "errores": [
            "Elegir por moda y no por los consumidores",
            "Definir la misma métrica de formas distintas en tablas distintas",
            "Ignorar el costo de mantener tablas anchas",
        ],
        "repreguntas": [
            "¿Dónde defines las métricas para que no se contradigan?",
            "¿Qué pasa cuando cambia una dimensión?",
            "¿Cómo medirías cuál modelo rinde mejor?",
        ],
    },
    {
        "id": "MOD-04", "area": "Modelado", "tipo": "concepto", "proyectos": [2, 4, 17],
        "es": "Llega un JSON cuyos campos a veces aparecen y a veces no. ¿Cómo lo modelas para que consultarlo sea fiable y barato sin perder información?",
        "en": "You receive JSON whose fields sometimes appear and sometimes don't. How do you model it so querying it is reliable and cheap without losing information?",
        "intencion": "Evalúa el manejo de datos semiestructurados: conservar el original, tipar lo estable, tratar arreglos y evolucionar el esquema.",
        "anclas": {
            1: "Guarda el JSON como texto y que cada quien lo interprete.",
            2: "Aplana todo sin considerar campos nuevos ni arreglos anidados.",
            3: "Conserva el crudo (tipo variante o texto), extrae los campos estables a columnas con tipo, trata los arreglos con `flatten`/`explode` en una tabla de grano distinto y define cómo se incorporan los campos nuevos (evolución de esquema).",
            4: "Además distingue qué es contrato y qué es oportunista, mide costo y rendimiento de consultar la variante frente a columnas materializadas y deja trazabilidad (versión del esquema, columna de sobrantes).",
        },
        "errores": [
            "Perder el JSON original",
            "Aplanar arreglos y multiplicar filas sin notarlo",
            "Depender de rutas del JSON sin pruebas",
        ],
        "repreguntas": [
            "¿Qué pasa con un arreglo anidado: cambia el grano?",
            "¿Cómo detectas que apareció un campo nuevo?",
            "¿Cuándo materializarías una ruta como columna?",
        ],
    },
]
