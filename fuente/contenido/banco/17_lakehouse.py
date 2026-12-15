# -*- coding: utf-8 -*-
"""Banco de preguntas · Lakehouse y formatos de tabla (Parquet, Delta, Iceberg)."""

BANCO = [
    {
        "id": "LKH-01", "area": "Lakehouse y formatos", "tipo": "tradeoff", "proyectos": [1, 6, 9],
        "es": "Tienes 2 TB en S3 que consultan varios equipos con motores distintos. Defiende con costo, complejidad y casos de uso: ¿los dejas como Parquet particionado o los conviertes en una tabla Delta o Iceberg?",
        "en": "You have 2 TB in S3 queried by several teams with different engines. Defend with cost, complexity and use cases: do you keep it as partitioned Parquet or convert it to a Delta or Iceberg table?",
        "intencion": "Evalúa si entiende qué agrega un formato de tabla abierto sobre Parquet (transacciones, evolución de esquema, time travel, mantenimiento) y si decide con necesidades y costos concretos, no por moda.",
        "anclas": {
            1: "“Iceberg o Delta es mejor porque es más moderno.”",
            2: "Sabe que agregan transacciones o time travel, pero no su costo (mantenimiento, compactación, compatibilidad) ni cuándo no hacen falta.",
            3: "Parquet son archivos; un formato de tabla agrega una capa de metadatos con transacciones ACID, evolución de esquema, time travel y `MERGE` o `DELETE` con lecturas consistentes. Decide por la necesidad: solo anexar y leer con un motor → Parquet particionado basta; correcciones, varios escritores o varios motores → formato de tabla. Reconoce el costo: compactar, limpiar versiones viejas y verificar que cada motor lo soporta.",
            4: "Además lo respalda con sus mediciones (bytes escaneados, tiempo, número de archivos), compara Delta e Iceberg según el motor y el catálogo que usará cada equipo, y explica cómo sería una migración reversible.",
        },
        "errores": [
            "Elegir por moda sin medir",
            "Ignorar el mantenimiento (compactación y limpieza)",
            "Creer que el formato de tabla reemplaza al catálogo y a los permisos",
        ],
        "repreguntas": [
            "¿Qué pasa si dos procesos escriben a la vez en cada opción?",
            "¿Qué mantenimiento exige la tabla y quién lo hace?",
            "¿Cambia tu decisión si solo un equipo consulta y nunca se corrige nada?",
        ],
    },
    {
        "id": "LKH-02", "area": "Lakehouse y formatos", "tipo": "depuracion", "proyectos": [11, 12, 14],
        "es": "Una tabla del lakehouse recibe un micro-lote por minuto y ya tiene 400 000 archivos pequeños; las consultas que tardaban 5 segundos ahora tardan minutos. ¿Cómo lo diagnosticas, cómo lo arreglas y qué cambias para que no se repita?",
        "en": "A lakehouse table receives one micro-batch per minute and now has 400,000 small files; queries that took 5 seconds now take minutes. How do you diagnose it, how do you fix it, and what do you change so it does not happen again?",
        "intencion": "Evalúa el diagnóstico del problema de archivos pequeños (costo por archivo, metadatos, paralelismo inútil) y las soluciones: compactación, tamaño objetivo de archivo y ajuste de cómo y cuándo se escribe.",
        "anclas": {
            1: "“Pondría un clúster más grande.”",
            2: "Sabe que son muchos archivos, pero no explica por qué eso es lento ni cómo se arregla.",
            3: "Lo confirma con métricas (número y tamaño medio de archivos, plan de consulta, tiempo de planificación). Cada archivo suma costo de apertura y de metadatos. Lo arregla compactando (`OPTIMIZE` o el procedimiento equivalente del formato) hacia archivos de cientos de MB, y lo previene escribiendo menos veces y más grande (trigger más espaciado u optimización automática). Limpia los archivos viejos respetando la retención.",
            4: "Además compara el costo del arreglo con el de no hacer nada, programa la compactación sin bloquear las lecturas y explica el compromiso entre frescura de los datos y tamaño de archivo.",
        },
        "errores": [
            "Escalar el cómputo sin tocar la causa",
            "Compactar sin una política de limpieza y retención",
            "No medir antes ni después",
        ],
        "repreguntas": [
            "¿Qué miras primero para confirmar que son los archivos?",
            "¿Qué pasa con las consultas que corren mientras compactas?",
            "¿Qué ganas y qué pierdes si escribes cada 10 minutos en vez de cada minuto?",
        ],
    },
    {
        "id": "LKH-03", "area": "Lakehouse y formatos", "tipo": "escenario", "proyectos": [1, 6, 18],
        "es": "Un cliente pide que borres sus datos (derecho al olvido), pero tu tabla conserva versiones anteriores por time travel y tus copias de seguridad duran 30 días. ¿Qué haces para que de verdad desaparezcan, cómo lo demuestras y qué cuesta conservar el historial?",
        "en": "A customer asks you to delete their data (right to erasure), but your table keeps earlier versions through time travel and your backups last 30 days. What do you do so the data truly disappears, how do you prove it, and what does keeping history cost?",
        "intencion": "Evalúa si entiende que `DELETE` en un formato de tabla crea una versión nueva y que las anteriores siguen existiendo hasta la limpieza, y si integra retención, copias de seguridad, tablas derivadas y evidencia.",
        "anclas": {
            1: "“Hago un `DELETE` y listo.”",
            2: "Sabe que el time travel conserva versiones, pero no cómo eliminar de verdad ni cómo demostrarlo.",
            3: "El `DELETE` produce una versión sin esas filas, pero las anteriores siguen leyendo el dato hasta que se limpian los archivos viejos (`VACUUM` o expiración de snapshots) tras la retención. Planifica: borrar, limpiar con cuidado, comprobar que ni las versiones, ni las tablas derivadas, ni las copias de seguridad lo conservan, y dejar evidencia dentro del plazo legal.",
            4: "Además lo previene desde el diseño (pseudonimización, llaves por persona que se pueden destruir, PII separada), cuantifica el costo de guardar historial y le comunica al cliente qué se borró y cuándo.",
        },
        "errores": [
            "Creer que `DELETE` elimina los archivos",
            "Olvidar las copias de seguridad y las tablas derivadas",
            "Acortar la retención sin pensar en la recuperación ante errores",
        ],
        "repreguntas": [
            "¿Dónde más podría estar ese dato (tablas derivadas, copias, logs)?",
            "¿Qué pierdes al reducir la retención del time travel?",
            "¿Cómo lo demostrarías ante una auditoría?",
        ],
    },
]
