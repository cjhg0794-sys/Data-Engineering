# -*- coding: utf-8 -*-
"""Cartas de patrón: el mismo problema, varias salidas.

Campos: id, titulo, problema, salidas[{id, t}], elige, trampa, pregunta.
Cada carta ≤ 110 palabras (el build avisa). `pregunta` va sin formato (se escapa).
"""

PATRONES = [
    {
        "id": "carga",
        "titulo": "Traer datos nuevos",
        "problema": "La fuente cambia cada día y el destino debe reflejarlo.",
        "salidas": [
            {"id": "A", "t": "**Carga completa:** simple y robusta; cara con volumen."},
            {"id": "B", "t": "**Incremental:** solo lo nuevo, por marca de tiempo; barata, pero pierde borrados."},
            {"id": "C", "t": "**CDC:** lees el log de cambios; captura todo, más piezas que operar."},
        ],
        "elige": "Completa si es barata; incremental si la marca es confiable; CDC si necesitas borrados e historia.",
        "trampa": "Confiar en un `updated_at` que no siempre se actualiza.",
        "pregunta": "¿Cómo detectas los borrados en una carga incremental?",
    },
    {
        "id": "republicado",
        "titulo": "Un mes republicado",
        "problema": "La fuente corrige el mes pasado y debes reemplazarlo sin duplicar.",
        "salidas": [
            {"id": "A", "t": "**Borrar y recargar la partición:** simple; ventana inconsistente si falla a la mitad."},
            {"id": "B", "t": "**`DELETE` + `INSERT` o `MERGE` transaccional** (Iceberg, Delta): atómico y reversible."},
            {"id": "C", "t": "**Reconstruir todo:** seguro, pero caro."},
        ],
        "elige": "Formato transaccional si corriges seguido; carpetas por partición si es raro y se tolera la ventana.",
        "trampa": "Reemplazar sin pensar en quién consulta durante el cambio.",
        "pregunta": "¿Qué ve un analista que consulta mientras reemplazas?",
    },
    {
        "id": "formato",
        "titulo": "Formato de tabla",
        "problema": "Guardas datos analíticos en el lago y alguien deberá corregirlos o cambiar el esquema.",
        "salidas": [
            {"id": "A", "t": "**Parquet en carpetas:** simple y universal; sin transacciones."},
            {"id": "B", "t": "**Iceberg:** formato abierto con snapshots; lo leen varios motores."},
            {"id": "C", "t": "**Delta:** transacciones y optimizaciones; integración más profunda en Databricks."},
        ],
        "elige": "Parquet si solo agregas datos; Iceberg o Delta si necesitas `MERGE`, *time travel* o evolución de esquema, según tu motor.",
        "trampa": "Elegir por moda sin revisar qué motores lo leen y lo escriben bien.",
        "pregunta": "¿Cuándo bastaría con Parquet?",
    },
    {
        "id": "frescura",
        "titulo": "¿Tiempo real?",
        "problema": "El negocio pide datos “en tiempo real”.",
        "salidas": [
            {"id": "A", "t": "**Batch:** simple y barato; latencia de minutos u horas."},
            {"id": "B", "t": "**Micro-batch:** lotes pequeños y frecuentes; buen punto medio."},
            {"id": "C", "t": "**Streaming continuo:** segundos; opera 24/7 y exige manejar datos tardíos."},
        ],
        "elige": "La opción más lenta que sostenga la decisión de negocio; sube solo si el valor lo justifica.",
        "trampa": "Aceptar “tiempo real” sin una definición medible.",
        "pregunta": "¿Qué decisión cambia si el dato llega en segundos y no en horas?",
    },
    {
        "id": "motor",
        "titulo": "Motor de consulta",
        "problema": "Necesitas consultar datos del lago de forma barata y segura.",
        "salidas": [
            {"id": "A", "t": "**Athena:** sin servidores, pagas por dato escaneado; ideal para uso ocasional."},
            {"id": "B", "t": "**Warehouse (Snowflake, Databricks SQL):** concurrencia y gobierno; pagas cómputo."},
            {"id": "C", "t": "**PostgreSQL en RDS:** familiar y con índices; pagas por hora aunque no lo uses y no escala como un lago."},
        ],
        "elige": "Mide con tus consultas: volumen, concurrencia y consumidores deciden.",
        "trampa": "Comparar con cachés en estados distintos.",
        "pregunta": "¿Cómo comparas costo y tiempo de forma justa?",
    },
    {
        "id": "api",
        "titulo": "API que falla",
        "problema": "La API responde con errores intermitentes y límites de tasa.",
        "salidas": [
            {"id": "A", "t": "**Reintentos con backoff y jitter:** resuelven fallas transitorias."},
            {"id": "B", "t": "**Circuit breaker:** corta las llamadas cuando la falla es sostenida."},
            {"id": "C", "t": "**DLQ y reproceso:** aparta lo irrecuperable y lo reintenta después."},
        ],
        "elige": "Combínalos: reintenta lo transitorio, corta lo sostenido y aparta lo permanente.",
        "trampa": "Reintentar errores permanentes (400, 401, 404).",
        "pregunta": "¿Cuándo dejas de reintentar y qué haces con lo pendiente?",
    },
    {
        "id": "tardios",
        "titulo": "Datos tardíos",
        "problema": "Llegan eventos después de cerrar el periodo.",
        "salidas": [
            {"id": "A", "t": "**Reabrir una ventana:** reprocesas los últimos días de forma idempotente."},
            {"id": "B", "t": "**Watermark:** esperas un retraso máximo y luego cierras (streaming)."},
            {"id": "C", "t": "**Corrección posterior:** un lote de reconciliación ajusta las cifras."},
        ],
        "elige": "Mide el retraso real: watermark en vivo y reconciliación para lo que llega después.",
        "trampa": "Particionar por fecha de carga en lugar de la fecha del evento.",
        "pregunta": "¿Qué cifras son provisionales y cómo se lo explicas al negocio?",
    },
    {
        "id": "esquema",
        "titulo": "El esquema cambia",
        "problema": "El origen agrega, renombra o cambia el tipo de una columna.",
        "salidas": [
            {"id": "A", "t": "**Fallar rápido:** validar contra el contrato y detener."},
            {"id": "B", "t": "**Evolución automática:** acepta columnas nuevas y avisa."},
            {"id": "C", "t": "**Columna de sobrantes:** guarda lo inesperado para revisarlo."},
        ],
        "elige": "Falla ante cambios que rompen; evoluciona lo aditivo; conserva siempre el dato crudo.",
        "trampa": "Una evolución automática que cambia el significado sin que nadie lo note.",
        "pregunta": "¿Qué cambio es compatible hacia atrás y cuál no?",
    },
    {
        "id": "orquestar",
        "titulo": "Orquestar",
        "problema": "Varias tareas deben correr en orden, con reintentos.",
        "salidas": [
            {"id": "A", "t": "**Programador simple (scheduler nativo):** poco que operar; sin dependencias."},
            {"id": "B", "t": "**Orquestador (Airflow):** dependencias, reintentos, backfills y visibilidad."},
            {"id": "C", "t": "**Eventos:** el dato nuevo dispara el proceso."},
        ],
        "elige": "Programador simple para un job; orquestador con dependencias y reprocesos; eventos para baja latencia.",
        "trampa": "Dependencias ocultas entre programadores sin una vista común.",
        "pregunta": "¿Qué señal te haría pasar de un programador simple a un orquestador?",
    },
    {
        "id": "costos",
        "titulo": "Consultas caras",
        "problema": "La factura de consultas sube y nadie sabe por qué.",
        "salidas": [
            {"id": "A", "t": "**Leer menos:** formato columnar, particiones, solo las columnas necesarias."},
            {"id": "B", "t": "**Limitar:** topes por consulta, monitores de recursos, presupuestos."},
            {"id": "C", "t": "**Atribuir:** etiquetas e historial de consultas por equipo."},
        ],
        "elige": "Primero atribuye y mide; luego reduce lo que más pesa.",
        "trampa": "Optimizar muchas consultas pequeñas mientras una grande concentra el gasto.",
        "pregunta": "¿Cómo demuestras que el ahorro no rompió el SLA?",
    },
    {
        "id": "compartir",
        "titulo": "Compartir datos",
        "problema": "Otro equipo o cuenta necesita tus datos.",
        "salidas": [
            {"id": "A", "t": "**Copiar:** aislamiento y rendimiento; duplicación y desfase."},
            {"id": "B", "t": "**Compartir en el origen:** acceso por roles o *data sharing*; una sola verdad."},
            {"id": "C", "t": "**Publicar una interfaz:** vista, API o tabla curada con contrato."},
        ],
        "elige": "Compartir en el origen si el gobierno es claro; copiar si necesitas aislamiento.",
        "trampa": "Copias sin dueño que se desactualizan.",
        "pregunta": "¿Cómo das acceso sin compartir credenciales?",
    },
    {
        "id": "filas-malas",
        "titulo": "Filas malas",
        "problema": "Hay registros inválidos y debes decidir qué hacer con ellos.",
        "salidas": [
            {"id": "A", "t": "**Borrar:** deja todo limpio; sin rastro para auditar."},
            {"id": "B", "t": "**Cuarentena:** los apartas en una tabla para revisarlos."},
            {"id": "C", "t": "**Marcar:** los dejas con una bandera de calidad."},
        ],
        "elige": "Cuarentena si importa auditar; marcar si el negocio decide; borrar solo con una regla acordada.",
        "trampa": "Eliminar sin medir cuántas son.",
        "pregunta": "¿Quién decide qué es una fila “mala”?",
    },
]
