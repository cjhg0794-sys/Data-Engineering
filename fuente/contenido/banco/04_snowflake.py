# -*- coding: utf-8 -*-
"""Banco de preguntas · Snowflake."""

BANCO = [
    {
        "id": "SNF-01", "area": "Snowflake", "tipo": "diseno", "proyectos": [2, 5, 10],
        "es": "Llegan archivos nuevos a S3 y necesitas cargarlos en Snowflake. ¿Qué formas hay de hacerlo (`COPY INTO`, Snowpipe, tablas externas o Iceberg) y cómo decides entre ellas?",
        "en": "New files land in S3 and you need to load them into Snowflake. What ways are there to do it (COPY INTO, Snowpipe, external or Iceberg tables) and how do you decide between them?",
        "intencion": "Evalúa el conocimiento de las rutas de carga, la autenticación segura hacia S3 y el manejo de errores e idempotencia en la carga.",
        "anclas": {
            1: "Subiría los archivos a mano desde la interfaz.",
            2: "Conoce `COPY INTO`, pero no lo compara con Snowpipe ni explica cómo se autentica contra S3.",
            3: "Compara `COPY INTO` por lotes (control y costo predecible), Snowpipe (carga continua disparada por eventos, menor latencia) y tablas externas o Iceberg (consultar en el lago sin cargar). Autentica con una *storage integration* y un rol, sin llaves. Sabe que `COPY` recuerda qué archivos ya cargó y cómo revisar errores.",
            4: "Además discute latencia vs. costo, el tamaño de archivo adecuado, `ON_ERROR`, esquemas cambiantes y la reconciliación de conteos entre origen y destino.",
        },
        "errores": [
            "Usar llaves de acceso en el *stage* en lugar de una storage integration",
            "Cargar muchísimos archivos diminutos",
            "No revisar los errores de carga",
        ],
        "repreguntas": [
            "¿Qué pasa si el mismo archivo se carga dos veces?",
            "¿Cómo sabes qué archivos fallaron y por qué?",
            "¿Cuándo elegirías una tabla externa?",
        ],
    },
    {
        "id": "SNF-02", "area": "Snowflake", "tipo": "escenario", "proyectos": [2, 19],
        "es": "La factura de Snowflake subió y el equipo sospecha de los warehouses. ¿Cómo investigas y qué palancas usas para controlar el costo sin frenar a los usuarios?",
        "en": "The Snowflake bill went up and the team suspects the warehouses. How do you investigate and which levers do you use to control cost without slowing users down?",
        "intencion": "Evalúa el modelo de costo por tiempo de cómputo, el dimensionamiento medido y los controles preventivos (suspensión automática, monitores de recursos).",
        "anclas": {
            1: "“Lo apagaría cuando no se use”, sin saber cómo.",
            2: "Conoce *auto-suspend* y los tamaños, pero cree que un warehouse más grande siempre cuesta más por consulta.",
            3: "Explica que se paga por tiempo de cómputo del warehouse, configura una suspensión automática corta, separa warehouses por carga (ingesta, BI, ad hoc), usa *resource monitors* y elige el tamaño midiendo tiempo y costo, porque uno mayor a veces termina antes y cuesta lo mismo.",
            4: "Además distingue escalar el tamaño de escalar clústeres por concurrencia, usa las cachés, detecta *spilling* y consultas costosas en el historial, y atribuye costo por etiquetas o *query tags*.",
        },
        "errores": [
            "Usar un solo warehouse enorme para todo",
            "Dejar una suspensión automática larga “por si acaso”",
            "Creer que un warehouse más pequeño siempre cuesta menos",
        ],
        "repreguntas": [
            "¿Cómo sabes que una consulta hizo *spilling*?",
            "¿Qué diferencia hay entre aumentar el tamaño y añadir clústeres?",
            "¿Cómo atribuyes el costo a cada equipo?",
        ],
    },
    {
        "id": "SNF-03", "area": "Snowflake", "tipo": "tradeoff", "proyectos": [7, 8],
        "es": "Necesitas mantener actualizada una tabla transformada a partir de datos que llegan continuamente. Compara una vista, una Dynamic Table y Streams + Tasks: ¿cuándo eliges cada una?",
        "en": "You need to keep a transformed table up to date from continuously arriving data. Compare a view, a Dynamic Table and Streams + Tasks: when do you pick each?",
        "intencion": "Evalúa la elección entre transformación declarativa e imperativa, y la conciencia del costo de mantener el dato fresco.",
        "anclas": {
            1: "No distingue una vista de una tabla.",
            2: "Conoce los nombres, pero no sabe cuál es declarativo ni cómo se actualiza cada uno.",
            3: "Vista: calcula cada vez que se consulta. Dynamic Table: declaras la consulta y un `TARGET_LAG`, y Snowflake gestiona el refresco. Streams + Tasks: capturas los cambios y programas tú la lógica (más control para `MERGE` y reglas especiales). Elige según complejidad, control y latencia.",
            4: "Además discute el costo del refresco continuo, refresco incremental vs. completo según la consulta, cómo monitorear el retraso (*lag*), el orden de dependencias y cómo comprobar que el resultado coincide con la lógica manual.",
        },
        "errores": [
            "Usar Streams + Tasks para todo, aunque algo declarativo bastaría",
            "Pedir el retraso mínimo sin medir el costo",
            "Ignorar que cada refresco consume cómputo",
        ],
        "repreguntas": [
            "¿Qué pasa con el costo si pides un lag muy corto?",
            "¿Cuándo no es posible el refresco incremental?",
            "¿Cómo pruebas que el resultado es correcto?",
        ],
    },
    {
        "id": "SNF-04", "area": "Snowflake", "tipo": "depuracion", "proyectos": [18, 20],
        "es": "Alguien ejecutó un `UPDATE` sin `WHERE` sobre una tabla de producción hace veinte minutos. ¿Cómo recuperas los datos y qué cambias para que no vuelva a pasar?",
        "en": "Someone ran an UPDATE without a WHERE clause on a production table twenty minutes ago. How do you recover the data and what do you change so it doesn't happen again?",
        "intencion": "Evalúa la respuesta a un incidente: recuperar con seguridad (Time Travel, clones), conocer los límites y prevenir con permisos y proceso.",
        "anclas": {
            1: "Restauraría “un respaldo viejo” o pediría los datos de nuevo.",
            2: "Sabe que existe Time Travel, pero no cómo usarlo ni cuáles son sus límites.",
            3: "Usa Time Travel (consultar `AT`/`BEFORE`, clonar la tabla al instante previo, validar y reemplazar; `UNDROP` si fue un `DROP`), conoce la retención y que Fail-safe no es de autoservicio, y previene con roles de solo lectura para personas, revisión de cambios y entornos con clones.",
            4: "Además considera el costo del almacenamiento por retención, comunica el incidente con un postmortem sin culpables y prueba periódicamente la recuperación.",
        },
        "errores": [
            "Creer que el Time Travel es ilimitado",
            "Sobrescribir la tabla original sin clonar y validar antes",
            "Cerrar el incidente sin postmortem ni cambios",
        ],
        "repreguntas": [
            "¿Qué pasa si ya venció el periodo de retención?",
            "¿Qué rol debería poder ejecutar `UPDATE` en producción?",
            "¿Cómo validas la recuperación antes de reemplazar la tabla?",
        ],
    },
]
