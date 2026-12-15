USE ROLE ACCOUNTADMIN;
USE WAREHOUSE DELAB_P02_WH;
USE SCHEMA DELAB_P02.CORE;

-- dim_zone: una fila por zona de taxi (la llave es el código que ya traen los viajes)
CREATE OR REPLACE TABLE DIM_ZONE AS
SELECT locationid AS zone_key, borough, zone, service_zone
FROM DELAB_P02.RAW.RAW_ZONES;

-- dim_payment: códigos del diccionario de datos de la TLC (+ una fila para lo que no encaje)
CREATE OR REPLACE TABLE DIM_PAYMENT AS
SELECT * FROM VALUES
  (0,  'Flex Fare'),
  (1,  'Tarjeta de crédito'),
  (2,  'Efectivo'),
  (3,  'Sin cargo'),
  (4,  'Disputa'),
  (5,  'Desconocido'),
  (6,  'Viaje anulado'),
  (-1, 'Sin clasificar')
AS t(payment_key, payment_name);
