USE ROLE ACCOUNTADMIN;

-- Orden: primero lo que depende de otras cosas (tarea y pipe), después la base con todo lo que contiene,
-- luego el cómputo y el freno, y al final la integración.
DROP TASK IF EXISTS DELAB_P02.RAW.T_CARGA_VIAJES;
DROP PIPE IF EXISTS DELAB_P02.RAW.PIPE_DEMO_P;
DROP DATABASE IF EXISTS DELAB_P02;               -- borra esquemas, tablas, stage y formatos
DROP WAREHOUSE IF EXISTS DELAB_P02_WH;
DROP RESOURCE MONITOR IF EXISTS DELAB_P02_RM;
DROP STORAGE INTEGRATION IF EXISTS DELAB_P02_S3;

-- Verifica: las tres listas deben salir SIN filas con tu nombre DELAB_P02
SHOW WAREHOUSES LIKE 'DELAB_P02%';
SHOW RESOURCE MONITORS LIKE 'DELAB_P02%';
SHOW INTEGRATIONS LIKE 'DELAB_P02%';
SHOW DATABASES LIKE 'DELAB_P02%';
