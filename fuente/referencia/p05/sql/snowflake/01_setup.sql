-- Opción B · Snowflake · preparación (se ejecuta UNA vez, en una worksheet).
-- Reemplaza TU-BUCKET y TU_INTEGRACION (la storage integration de la Misión 02; el rol de AWS que usa debe poder LEER este bucket).
USE ROLE ACCOUNTADMIN;     -- o el rol con el que trabajaste en la Misión 02

CREATE WAREHOUSE IF NOT EXISTS DELAB_P05_WH
  WAREHOUSE_SIZE = 'XSMALL' AUTO_SUSPEND = 60 AUTO_RESUME = TRUE INITIALLY_SUSPENDED = TRUE;
-- ALTER WAREHOUSE DELAB_P05_WH SET RESOURCE_MONITOR = TU_MONITOR;    -- el de la Misión 02, si lo conservas

CREATE DATABASE IF NOT EXISTS DELAB_P05;
CREATE SCHEMA IF NOT EXISTS DELAB_P05.CURATED;
CREATE SCHEMA IF NOT EXISTS DELAB_P05.MART;

CREATE FILE FORMAT IF NOT EXISTS DELAB_P05.CURATED.PQ TYPE = PARQUET;

-- Un stage externo = un puntero al Parquet que dejó quality.py en S3 (no copia nada todavía).
CREATE STAGE IF NOT EXISTS DELAB_P05.CURATED.STG_CURATED
  URL = 's3://TU-BUCKET/curated/'
  STORAGE_INTEGRATION = TU_INTEGRACION
  FILE_FORMAT = DELAB_P05.CURATED.PQ;

LIST @DELAB_P05.CURATED.STG_CURATED;      -- debe listar los archivos .parquet de curated/

CREATE TABLE IF NOT EXISTS DELAB_P05.CURATED.FACT_ORDERS (
  order_id STRING, customer_id STRING, product_id STRING,
  quantity NUMBER, unit_price_cents NUMBER, revenue_cents NUMBER,
  status STRING, order_date DATE
);
CREATE TABLE IF NOT EXISTS DELAB_P05.CURATED.DIM_CUSTOMER (
  customer_id STRING, name STRING, email_hash STRING, country STRING, signup_date DATE
);
CREATE TABLE IF NOT EXISTS DELAB_P05.CURATED.DIM_PRODUCT (
  product_id STRING, name STRING, category STRING, list_price_cents NUMBER
);
CREATE TABLE IF NOT EXISTS DELAB_P05.MART.DAILY_SALES (
  order_date DATE, category STRING, country STRING,
  orders NUMBER, units NUMBER, revenue_cents NUMBER,
  refunded_orders NUMBER, cancelled_orders NUMBER
);
