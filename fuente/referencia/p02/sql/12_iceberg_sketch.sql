-- BOCETO DE LECTURA · NO lo ejecutes tal cual: los nombres de parámetros y la sintaxis cambian entre versiones.
-- Verifica cada sentencia en la documentación oficial de "Apache Iceberg tables" de Snowflake antes de intentarlo.
--
-- Idea (opción C): Snowflake LEE una tabla Iceberg que ya vive en S3 y está registrada en AWS Glue
-- (por ejemplo, la que creaste con Athena en la Misión 01). No copia los datos: los lee donde están.
-- Athena sigue siendo quien ESCRIBE; Snowflake solo consulta.

-- 1) Un volumen externo: dónde están los archivos de la tabla (necesita SU PROPIO rol de IAM con confianza + external ID)
CREATE EXTERNAL VOLUME delab_p02_vol
  STORAGE_LOCATIONS = ((
    NAME = 'iceberg_s3'
    STORAGE_PROVIDER = 'S3'
    STORAGE_BASE_URL = 's3://TU-BUCKET/curated/'
    STORAGE_AWS_ROLE_ARN = 'arn:aws:iam::TU_CUENTA:role/ROL-PARA-EL-VOLUMEN'
  ));

-- 2) Una integración de catálogo: quién sabe cuál es la versión vigente de la tabla (aquí, AWS Glue; OTRO rol de IAM)
CREATE CATALOG INTEGRATION delab_p02_glue
  CATALOG_SOURCE = GLUE
  CATALOG_NAMESPACE = 'NOMBRE_DE_TU_BASE_EN_GLUE'
  TABLE_FORMAT = ICEBERG
  GLUE_AWS_ROLE_ARN = 'arn:aws:iam::TU_CUENTA:role/ROL-PARA-GLUE'
  GLUE_CATALOG_ID = 'TU_CUENTA'
  GLUE_REGION = 'us-east-1'
  ENABLED = TRUE;

-- 3) La tabla Iceberg de solo lectura
CREATE ICEBERG TABLE viajes_iceberg
  EXTERNAL_VOLUME = 'delab_p02_vol'
  CATALOG = 'delab_p02_glue'
  CATALOG_TABLE_NAME = 'NOMBRE_DE_LA_TABLA_EN_GLUE';

-- Cuenta lo que necesitaste: 3 objetos en Snowflake + 2 roles de IAM con su relación de confianza + la tabla ya existente en Glue.
-- Y cada vez que Athena escribe, Snowflake debe REFRESCAR para ver la nueva versión.
