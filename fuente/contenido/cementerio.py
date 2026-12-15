# -*- coding: utf-8 -*-
"""Cementerio de tecnologías: se enseña a RECONOCERLAS, no a usarlas.

Este archivo SÍ puede nombrar lo legado (el linter de modernidad lo exceptúa).
Campos: k, fue, porque, hoy. Se renderiza con inline() (admite **negrita** y `código`).
"""

CEMENTERIO = [
    {
        "k": "MapReduce y HDFS",
        "fue": "El modelo original de Hadoop: programas que *mapean* y *reducen* datos guardados en un sistema de archivos distribuido sobre discos de un clúster propio.",
        "porque": "Escribía a disco entre cada paso (lento), era verboso de programar y obligaba a operar un clúster fijo. La nube separó el almacenamiento del cómputo y Spark lo reemplazó.",
        "hoy": "Datos en **S3** (almacenamiento de objetos) con cómputo elástico: **Spark**, SQL en un warehouse o **Athena**, y formatos abiertos como Parquet, Iceberg y Delta.",
    },
    {
        "k": "Hive + Oozie + Sqoop",
        "fue": "La pila clásica de Hadoop: tablas en Hive sobre HDFS, flujos programados con Oozie (en XML) y copias desde bases relacionales con Sqoop.",
        "porque": "Cada pieza se operaba por separado, con configuración frágil y errores difíciles de depurar. Los servicios administrados y los formatos de tabla modernos cubrieron lo mismo con menos piezas.",
        "hoy": "Catálogos (**Glue Data Catalog**, **Unity Catalog**), orquestación con **Airflow** y carga de bases operativas con **CDC** o conectores administrados.",
    },
    {
        "k": "Arquitectura Lambda (batch + speed)",
        "fue": "Dos caminos para el mismo dato: una capa batch (exacta, lenta) y una capa de velocidad (rápida, aproximada), mezcladas en una capa de servicio. No tiene relación con AWS Lambda.",
        "porque": "Obligaba a escribir y mantener la lógica dos veces y a que ambos resultados coincidieran. Era costosa y propensa a discrepancias.",
        "hoy": "Un solo código con motores que unifican batch y streaming (arquitectura **kappa**), tablas incrementales sobre formatos transaccionales y una **reconciliación** puntual cuando hace falta.",
    },
    {
        "k": "Mounts de DBFS y hive_metastore",
        "fue": "En Databricks se montaba el almacenamiento de objetos con `dbutils.fs.mount` y las tablas vivían en el metastore de Hive del workspace.",
        "porque": "Las credenciales quedaban compartidas por todo el workspace, sin permisos finos, sin linaje y sin gobierno entre workspaces.",
        "hoy": "**Unity Catalog** con *external locations* y *volumes*: permisos por grants a grupos, linaje y auditoría, y acceso a S3 mediante roles, sin llaves.",
    },
    {
        "k": "SubDAGs y parámetros viejos de Airflow",
        "fue": "`SubDagOperator`, `schedule_interval`, `provide_context` y operadores que pasaban datos con `**kwargs`: el estilo de Airflow 1.x y de las primeras 2.x.",
        "porque": "Los SubDAGs bloqueaban workers y eran difíciles de depurar; la programación se unificó en `schedule` y TaskFlow simplificó el paso de datos. Airflow 3 eliminó lo obsoleto.",
        "hoy": "**TaskFlow API** (`@dag`, `@task`), `schedule`, grupos de tareas (`TaskGroup`) y **assets** para dependencias basadas en datos.",
    },
    {
        "k": "Llaves de acceso estáticas",
        "fue": "Crear un usuario IAM con llaves de acceso de larga duración y pegarlas en el código, en archivos de configuración o en variables de un servidor de CI.",
        "porque": "Se filtran (repositorios, logs, laptops), no expiran y se reutilizan sin control. Son una causa clásica de incidentes de seguridad.",
        "hoy": "**IAM Identity Center (SSO)** y **roles** con credenciales temporales; secretos solo en un gestor (**Secrets Manager**); en Snowflake, autenticación por par de llaves u OAuth.",
    },
    {
        "k": "ZooKeeper en Kafka",
        "fue": "Kafka dependía de un clúster aparte de ZooKeeper para guardar metadatos y elegir al líder de cada partición.",
        "porque": "Más piezas que operar, más puntos de falla y límites de escala. Kafka incorporó su propio protocolo de consenso (KRaft) y las versiones actuales funcionan sin ZooKeeper.",
        "hoy": "**KRaft** integrado en Kafka, o servicios administrados de streaming (Kinesis, Kafka administrado) donde ya no operas el coordinador.",
    },
    {
        "k": "Spark solo con RDD",
        "fue": "Escribir todo con `RDD` y funciones anónimas, sin esquema, procesando objetos fila por fila.",
        "porque": "Sin esquema, el optimizador (Catalyst) no podía mejorar el plan; el código era lento y difícil de leer, y en Python además se serializaba fila a fila.",
        "hoy": "**DataFrames** y **Spark SQL** con funciones nativas, que el optimizador y **Photon** aceleran. Los RDD quedan para casos muy especiales.",
    },
    {
        "k": "Cron + scripts de shell como ETL",
        "fue": "Un `crontab` en un servidor que ejecutaba scripts encadenados por hora, sin más control que mirar los logs.",
        "porque": "Sin reintentos, sin dependencias, sin visibilidad ni alertas. Si el servidor se caía nadie se enteraba, y reprocesar días pasados era un trabajo manual.",
        "hoy": "Orquestadores (**Airflow**) o programadores nativos con tareas **idempotentes**, reintentos, alertas y observabilidad.",
    },
    {
        "k": "Warehouse on-prem monolítico y ETL de arrastrar y soltar",
        "fue": "Un único almacén de datos en servidores propios, dimensionado para el pico, alimentado por herramientas gráficas propietarias que transformaban *antes* de cargar.",
        "porque": "Se pagaba por capacidad ociosa, el almacenamiento y el cómputo escalaban juntos y la lógica quedaba escondida en una interfaz, sin control de versiones ni pruebas.",
        "hoy": "Almacenamiento barato en **S3** y cómputo elástico; **ELT**: cargas el dato crudo y transformas con SQL versionado y probado (por ejemplo, **dbt**), pagando por uso.",
    },
]
