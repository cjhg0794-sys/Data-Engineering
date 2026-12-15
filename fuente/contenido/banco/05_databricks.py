# -*- coding: utf-8 -*-
"""Banco de preguntas · Databricks."""

BANCO = [
    {
        "id": "DBX-01", "area": "Databricks", "tipo": "concepto", "proyectos": [5, 6, 10],
        "es": "Explícame la arquitectura medallion (bronze, silver, gold): ¿qué decisiones concretas tomas en cada capa y cuándo NO la usarías tal cual?",
        "en": "Explain the medallion architecture (bronze, silver, gold): what concrete decisions do you make in each layer, and when would you not use it as is?",
        "intencion": "Evalúa si entiende el propósito de cada capa (reprocesar, limpiar, servir) y si puede criticar el patrón en lugar de aplicarlo por costumbre.",
        "anclas": {
            1: "Dice que son “tres carpetas”.",
            2: "Describe las capas, pero no qué cambia de una a otra ni por qué.",
            3: "Bronze conserva el dato crudo con metadatos de ingesta (permite reprocesar); silver limpia, deduplica y conforma con reglas de calidad; gold modela para el consumo (agregados, marts). Sabe reprocesar desde bronze y cuándo es excesivo (fuente pequeña, un solo consumidor).",
            4: "Además discute contratos entre capas, cuarentena y expectativas de calidad, el costo y la latencia de las capas intermedias, el particionado o *clustering* por capa y alternativas más cortas (ELT directo a un mart).",
        },
        "errores": [
            "Aplicar tres capas a todo sin criterio",
            "Limpiar en bronze y perder el dato original",
            "No saber reprocesar desde bronze",
        ],
        "repreguntas": [
            "¿Qué harías si descubres un error en la lógica de silver de hace dos semanas?",
            "¿Dónde pones las reglas de calidad?",
            "¿Cuándo un pipeline no necesita las tres capas?",
        ],
    },
    {
        "id": "DBX-02", "area": "Databricks", "tipo": "tradeoff", "proyectos": [6, 12],
        "es": "Llegan archivos nuevos todo el día a un volumen o a S3. ¿Cómo los ingieres en Databricks y por qué: con Auto Loader, con `COPY INTO` o releyendo la carpeta completa cada vez?",
        "en": "New files arrive all day in a volume or in S3. How do you ingest them in Databricks and why: with Auto Loader, with COPY INTO, or by re-reading the whole folder every time?",
        "intencion": "Mide si entiende la ingesta incremental de archivos (estado, checkpoint, esquema cambiante) y su costo frente a releer todo.",
        "anclas": {
            1: "Leería toda la carpeta cada vez.",
            2: "Conoce Auto Loader, pero no sabe qué ventaja tiene ni qué estado guarda.",
            3: "Auto Loader descubre archivos nuevos de forma incremental (guarda estado en el checkpoint), maneja la evolución de esquema y escala a muchos archivos. `COPY INTO` es idempotente y simple para cargas por lote más pequeñas. Releer todo es caro e inseguro.",
            4: "Además usa la columna de datos rescatados para esquemas cambiantes, compara listado de directorios vs. notificaciones, ejecuta como lote incremental con `availableNow` y sabe reprocesar tras un error.",
        },
        "errores": [
            "Releer toda la carpeta y deduplicar después",
            "Ignorar el esquema que cambia",
            "Perder el checkpoint y duplicar datos",
        ],
        "repreguntas": [
            "¿Qué pasa si borras el checkpoint?",
            "¿Cuándo usarías `availableNow` en lugar de un stream continuo?",
            "¿Cómo manejas una columna nueva en el origen?",
        ],
    },
    {
        "id": "DBX-03", "area": "Databricks", "tipo": "diseno", "proyectos": [6, 18, 24],
        "es": "¿Qué problema resuelve Unity Catalog? ¿Cómo organizarías catálogos, esquemas y permisos para equipos de ingeniería, analítica y ciencia de datos?",
        "en": "What problem does Unity Catalog solve? How would you organize catalogs, schemas and permissions for engineering, analytics and data science teams?",
        "intencion": "Evalúa el entendimiento del gobierno centralizado de datos: jerarquía, permisos por grupos, acceso a almacenamiento sin llaves y auditoría.",
        "anclas": {
            1: "“Es donde están las tablas.”",
            2: "Sabe que es el gobierno centralizado, pero no explica la jerarquía ni los permisos.",
            3: "Explica metastore, catálogo, esquema y tabla o volumen; permisos con *grants* a grupos (no a personas); separación por entorno o dominio; linaje y auditoría; y acceso a S3 mediante credenciales y ubicaciones externas, sin llaves.",
            4: "Además compara organizar por dominio vs. por entorno, aplica seguridad a nivel de fila y columna (filtros y máscaras), gobierna datos compartidos entre *workspaces* y razona qué granularidad de permisos es mantenible.",
        },
        "errores": [
            "Dar permisos a usuarios individuales",
            "Mezclar entornos en el mismo esquema",
            "Acceder al almacenamiento con credenciales compartidas en lugar de ubicaciones externas gobernadas",
        ],
        "repreguntas": [
            "¿Cómo darías a una analista acceso solo a ciertas columnas?",
            "¿Cómo ves quién consultó una tabla?",
            "¿Dónde pondrías la separación entre desarrollo y producción?",
        ],
    },
    {
        "id": "DBX-04", "area": "Databricks", "tipo": "depuracion", "proyectos": [14],
        "es": "Un job de Spark en Databricks tarda mucho más que ayer y en la interfaz ves unas pocas tareas que tardan muchísimo más que el resto. ¿Qué crees que pasa y qué haces?",
        "en": "A Spark job in Databricks takes much longer than yesterday and in the UI you see a few tasks taking far longer than the rest. What do you think is happening and what do you do?",
        "intencion": "Mide el diagnóstico de rendimiento distribuido: reconocer *data skew*, confirmarlo con evidencia y comparar remedios sin recurrir a más cómputo por reflejo.",
        "anclas": {
            1: "Subiría el tamaño del clúster.",
            2: "Dice “es skew”, pero no sabe confirmarlo ni corregirlo.",
            3: "Reconoce *data skew* (pocas llaves concentran los datos) y lo confirma en el plan o en la distribución de tiempos por tarea y el *shuffle*. Compara soluciones: *salting*, *broadcast join* si una tabla es pequeña, ajustar particiones y la ejecución adaptativa (AQE).",
            4: "Además distingue skew de archivos pequeños y de *spill*, explica cuándo más cómputo no ayuda, mide antes y después, y deja una prueba o alerta; considera Photon y la organización física de los datos.",
        },
        "errores": [
            "Aumentar nodos sin diagnosticar",
            "Usar `repartition` sin entender el costo del shuffle",
            "Hacer *broadcast* de una tabla grande",
        ],
        "repreguntas": [
            "¿Cómo confirmarías que una sola llave es la culpable?",
            "¿Cuándo hacer *broadcast* es mala idea?",
            "¿Qué métrica mirarías en la interfaz de Spark?",
        ],
    },
]
