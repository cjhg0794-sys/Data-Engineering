-- Contexto de esta hoja: administrador de la cuenta (en tu prueba ya lo eres)
USE ROLE ACCOUNTADMIN;

-- 1) El cómputo: un warehouse XSMALL que se apaga solo
CREATE WAREHOUSE IF NOT EXISTS DELAB_P02_WH
  WAREHOUSE_SIZE      = 'XSMALL'
  AUTO_SUSPEND        = 60      -- segundos sin consultas antes de apagarse
  AUTO_RESUME         = TRUE    -- se enciende solo cuando llega una consulta
  INITIALLY_SUSPENDED = TRUE;   -- nace apagado: no gasta nada hasta que lo uses

-- 2) El freno: un resource monitor con tope de 3 créditos al mes
CREATE RESOURCE MONITOR IF NOT EXISTS DELAB_P02_RM
  WITH CREDIT_QUOTA = 3
  FREQUENCY = MONTHLY
  START_TIMESTAMP = IMMEDIATELY
  TRIGGERS ON 50  PERCENT DO NOTIFY
           ON 80  PERCENT DO NOTIFY
           ON 100 PERCENT DO SUSPEND;

-- 3) Conecta el freno con el warehouse
ALTER WAREHOUSE DELAB_P02_WH SET RESOURCE_MONITOR = DELAB_P02_RM;

-- 4) Tu base de datos (TRANSIENT: sin copia de seguridad extra, más barata) y sus dos esquemas
CREATE TRANSIENT DATABASE IF NOT EXISTS DELAB_P02 DATA_RETENTION_TIME_IN_DAYS = 1;
CREATE SCHEMA IF NOT EXISTS DELAB_P02.RAW;    -- lo que llega, tal cual
CREATE SCHEMA IF NOT EXISTS DELAB_P02.CORE;   -- el modelo estrella

-- 5) Comprueba que existe todo
SHOW WAREHOUSES LIKE 'DELAB_P02%';
SHOW RESOURCE MONITORS LIKE 'DELAB_P02%';
SHOW SCHEMAS IN DATABASE DELAB_P02;
