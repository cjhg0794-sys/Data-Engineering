USE ROLE ACCOUNTADMIN;

-- La integración: el "pase de visitante" que Snowflake usará para entrar a TU bucket.
-- Reemplaza TU_CUENTA (12 dígitos de AWS) y TU-BUCKET.
CREATE STORAGE INTEGRATION IF NOT EXISTS DELAB_P02_S3
  TYPE = EXTERNAL_STAGE
  STORAGE_PROVIDER = 'S3'
  ENABLED = TRUE
  STORAGE_AWS_ROLE_ARN = 'arn:aws:iam::TU_CUENTA:role/delab-p02-snowflake-role'
  STORAGE_ALLOWED_LOCATIONS = ('s3://TU-BUCKET/raw/');   -- solo esta carpeta; ninguna otra

-- Busca en el resultado dos filas y cópialas:
--   STORAGE_AWS_IAM_USER_ARN   (quién va a tocar la puerta: la identidad de Snowflake)
--   STORAGE_AWS_EXTERNAL_ID    (la contraseña compartida que AWS exigirá)
DESC INTEGRATION DELAB_P02_S3;
