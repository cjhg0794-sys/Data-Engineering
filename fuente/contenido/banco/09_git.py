# -*- coding: utf-8 -*-
"""Banco de preguntas · Git."""

BANCO = [
    {
        "id": "GIT-01", "area": "Git", "tipo": "conducta", "proyectos": [5, 23],
        "es": "Cuéntame cómo trabajas con ramas y Pull Requests en un repositorio de datos: ¿qué debe tener un buen PR de un cambio en un pipeline y qué revisas en el de otra persona?",
        "en": "Tell me how you work with branches and Pull Requests in a data repository: what should a good PR for a pipeline change include, and what do you look for when reviewing someone else's?",
        "intencion": "Evalúa hábitos de colaboración: cambios pequeños, evidencia de que el cambio funciona y una revisión que mire el impacto en los datos.",
        "anclas": {
            1: "Hace *commit* directo a `main`.",
            2: "Usa ramas, pero los PR son enormes y sin descripción.",
            3: "Ramas cortas y PR pequeños con una descripción del porqué y evidencia (conteos antes y después, pruebas); sin secretos ni datos en el repositorio. Al revisar mira corrección, idempotencia, impacto aguas abajo, nombres y pruebas.",
            4: "Además usa convenciones de commits y protección de `main`, plantillas de PR, revisa con cuidado los cambios de esquema, y sabe revertir con seguridad y desplegar de forma gradual.",
        },
        "errores": [
            "PR gigantes que nadie puede revisar",
            "Subir datos o credenciales al repositorio",
            "Mensajes de commit como “fix” o “cambios”",
        ],
        "repreguntas": [
            "¿Qué evidencia pondrías en el PR de un cambio en una transformación?",
            "¿Cómo revisas un cambio de esquema?",
            "¿Cuándo revertirías en lugar de arreglar hacia adelante?",
        ],
    },
    {
        "id": "GIT-02", "area": "Git", "tipo": "depuracion", "proyectos": [0, 18],
        "es": "Subiste por error un archivo con una credencial y ya hiciste `push`. ¿Qué haces, en qué orden y por qué?",
        "en": "You accidentally committed a file containing a credential and you've already pushed. What do you do, in what order, and why?",
        "intencion": "Evalúa la respuesta a una filtración de secretos: la credencial se considera comprometida, se rota primero y después se limpia y se previene.",
        "anclas": {
            1: "Borra el archivo en un commit nuevo.",
            2: "Sabe que hay que cambiar la credencial, pero no el orden ni cómo limpiar el historial.",
            3: "Primero revoca o rota la credencial (borrar el commit no basta porque ya estuvo expuesta), revisa los registros de uso para detectar accesos, luego limpia el historial si procede y añade prevención (`.gitignore`, escaneo de secretos). Avisa según la política.",
            4: "Además diferencia un repositorio público de uno privado, explica por qué copias, *forks* y cachés persisten, automatiza el escaneo antes del commit o en el servidor y usa credenciales de corta duración para reducir el impacto.",
        },
        "errores": [
            "Reescribir el historial sin rotar la credencial",
            "No revisar si la credencial se usó",
            "No avisar a nadie",
        ],
        "repreguntas": [
            "¿Por qué no basta con borrar el commit?",
            "¿Cómo reducirías el impacto de que vuelva a pasar?",
            "¿A quién avisarías y qué le dirías?",
        ],
    },
    {
        "id": "GIT-03", "area": "Git", "tipo": "tradeoff", "proyectos": [5],
        "es": "Explícame la diferencia entre `merge`, `rebase` y `squash`, y cuándo usas cada uno en un equipo. ¿Cómo resuelves un conflicto en un modelo SQL que tocaron dos personas?",
        "en": "Explain the difference between merge, rebase and squash, and when you use each one on a team. How do you resolve a conflict in a SQL model that two people touched?",
        "intencion": "Evalúa el dominio práctico del flujo de Git en equipo: historial, trazabilidad, seguridad al reescribirlo y resolución de conflictos.",
        "anclas": {
            1: "No sabe la diferencia.",
            2: "Conoce las palabras, pero no las consecuencias (historial reescrito, trazabilidad).",
            3: "`merge` preserva el historial y es seguro en ramas compartidas; `rebase` reescribe para lograr un historial lineal (solo en ramas propias aún no publicadas); `squash` condensa los commits de una rama de trabajo. Elige por la política del equipo y resuelve conflictos entendiendo ambos cambios y ejecutando las pruebas después.",
            4: "Además explica `git bisect`, `git revert` vs. `git reset`, el `reflog` para recuperar errores y cómo estructurar los modelos para reducir conflictos.",
        },
        "errores": [
            "Hacer `rebase` sobre ramas compartidas",
            "Forzar un `push` sin coordinar",
            "Resolver un conflicto sin ejecutar las pruebas",
        ],
        "repreguntas": [
            "¿Cuándo no deberías hacer `rebase`?",
            "¿Cómo recuperas un commit que “perdiste”?",
            "¿Cómo reduces los conflictos en archivos que todos tocan?",
        ],
    },
]
