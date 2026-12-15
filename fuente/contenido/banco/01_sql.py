# -*- coding: utf-8 -*-
"""Banco de preguntas · SQL."""

BANCO = [
    {
        "id": "SQL-01", "area": "SQL", "tipo": "tradeoff", "proyectos": [4, 7, 8],
        "es": "Tienes una tabla de eventos con registros repetidos por cliente y necesitas quedarte solo con el más reciente de cada uno. ¿Qué opciones tienes y cómo eliges entre ellas?",
        "en": "You have an events table with repeated records per customer and you need to keep only the latest one for each. What options do you have and how do you choose between them?",
        "intencion": "Mide si distingue *deduplicar* de *elegir al ganador* con un criterio determinista, y si compara alternativas (ventana, agregación, `MERGE`) con su costo.",
        "anclas": {
            1: "Propone `DISTINCT` sin ver que no decide cuál registro se conserva.",
            2: "Conoce `row_number()` pero no define el desempate ni explica por qué prefiere esa opción.",
            3: "Usa `row_number()` (o `QUALIFY` si el motor lo tiene) con `ORDER BY` determinista y desempate. Compara con agregar `max_by`/`max` y unir de vuelta, y con `MERGE` al escribir. Sabe qué pasa con nulos en la columna de orden.",
            4: "Además razona el costo de ordenar por partición, las claves muy calientes (skew), dónde conviene deduplicar (al escribir o al leer), la idempotencia y cómo probar que no quedaron duplicados.",
        },
        "errores": [
            "Usar `DISTINCT *` creyendo que deja “el último”",
            "Ordenar solo por timestamp y dejar los empates sin resolver",
            "Ignorar los nulos de la columna de orden",
        ],
        "repreguntas": [
            "¿Qué pasa si dos registros tienen exactamente el mismo `updated_at`?",
            "¿Deduplicarías al cargar o al consultar? ¿Qué cambia en costo y consistencia?",
            "¿Y si una sola clave tiene millones de filas?",
        ],
    },
    {
        "id": "SQL-02", "area": "SQL", "tipo": "depuracion", "proyectos": [8, 14],
        "es": "Una consulta que tardaba segundos ahora tarda minutos y nadie cambió el código. ¿Cómo investigas?",
        "en": "A query that used to run in seconds now takes minutes and nobody changed the code. How do you investigate?",
        "intencion": "Evalúa el método de diagnóstico: medir antes de cambiar, leer el plan de ejecución y separar causas (volumen, plan, cómputo, concurrencia).",
        "anclas": {
            1: "Responde “subiría el cómputo” o “crearía un índice” sin mirar nada.",
            2: "Sabe que existe el plan de ejecución pero no lo interpreta; cambia varias cosas a la vez.",
            3: "Empieza por medir: *query profile*/plan, bytes escaneados y filas por operador, y lo compara con una ejecución buena anterior. Revisa el crecimiento de los datos, cambios de esquema y joins que multiplican filas. Cambia una cosa a la vez.",
            4: "Además separa causas (poda perdida, *skew*, archivos pequeños, *spilling*, cola por concurrencia), propone una prueba por hipótesis, estima el costo del arreglo y deja una línea base o una alerta para detectarlo antes.",
        },
        "errores": [
            "Subir el cómputo antes de entender la causa",
            "Reescribir la consulta sin comparar el plan antes y después",
            "Suponer que los datos no cambiaron",
        ],
        "repreguntas": [
            "¿Qué dos números mirarías primero en el plan?",
            "¿Cómo distingues si el problema es el escaneo o el join?",
            "¿Cómo harías para enterarte antes de que lo reporte un usuario?",
        ],
    },
    {
        "id": "SQL-03", "area": "SQL", "tipo": "escenario", "proyectos": [5, 8, 10],
        "es": "Después de unir pedidos con pagos, el dashboard muestra casi el doble de ingresos que finanzas. ¿Qué crees que pasó y cómo lo comprobarías?",
        "en": "After joining orders with payments, the dashboard shows almost double the revenue finance reports. What do you think happened and how would you verify it?",
        "intencion": "Evalúa la comprensión del grano (*grain*) y del *fan-out* en joins uno-a-muchos, y el hábito de conciliar contra una fuente de verdad.",
        "anclas": {
            1: "Dice que “los datos están mal” sin examinar la consulta ni el grano de las tablas.",
            2: "Sospecha duplicados, pero propone `DISTINCT` para taparlos.",
            3: "Identifica el fan-out de un join uno-a-muchos. Lo verifica comparando conteos y llaves antes y después del join, y lo corrige agregando antes de unir o cambiando el grano.",
            4: "Además define pruebas automáticas (unicidad de la llave, conteo esperado), explica cómo detectarlo en producción y acuerda con finanzas qué definición de ingreso usa el dashboard (pagos parciales, reembolsos).",
        },
        "errores": [
            "Aplicar `DISTINCT` o `count(distinct)` para esconder el duplicado",
            "Unir tablas sin conocer el grano de cada una",
            "No conciliar contra una fuente de verdad",
        ],
        "repreguntas": [
            "¿Cuál es el grano de cada tabla?",
            "¿Qué prueba pondrías para que esto no vuelva a ocurrir?",
            "¿Y si un pedido tiene pagos parciales y reembolsos?",
        ],
    },
    {
        "id": "SQL-04", "area": "SQL", "tipo": "diseno", "proyectos": [8],
        "es": "Te piden el número de usuarios activos de los últimos 7 días, calculado para cada día del último trimestre. ¿Cómo lo planteas, antes y después de escribir el SQL?",
        "en": "You're asked for the number of active users over the trailing 7 days, computed for each day of the last quarter. How do you approach it, before and after writing the SQL?",
        "intencion": "Mide si acuerda con el negocio qué significa “activo”, si maneja los días sin datos (*date spine*) y si entiende las ventanas móviles y su costo.",
        "anclas": {
            1: "Cuenta eventos por día sin definir qué es “activo” ni la ventana.",
            2: "Usa una ventana, pero omite los días sin actividad y confunde `ROWS` con `RANGE`.",
            3: "Define “activo” con el negocio, genera un calendario para incluir los días vacíos, calcula con ventana o autounión, y explica `ROWS` vs `RANGE`, el costo de `count(distinct)` y la zona horaria al truncar a día.",
            4: "Además propone alternativas baratas (tabla diaria incremental de usuarios activos, *sketches* como HyperLogLog), maneja eventos tardíos y valida el resultado con una muestra calculada a mano.",
        },
        "errores": [
            "Olvidar los días sin eventos",
            "Contar eventos en vez de usuarios distintos",
            "Truncar fechas sin considerar la zona horaria",
        ],
        "repreguntas": [
            "¿Qué pasa con un evento que llega tarde?",
            "¿Cómo lo harías barato con miles de millones de filas?",
            "¿Dónde dejarías escrita la definición de “activo” para que todos la usen igual?",
        ],
    },
]
