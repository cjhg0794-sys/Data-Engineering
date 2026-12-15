CREATE DATABASE IF NOT EXISTS delab_p01;

CREATE EXTERNAL TABLE IF NOT EXISTS delab_p01.raw_tlc_trips (
  vendorid               int,
  tpep_pickup_datetime   timestamp,
  tpep_dropoff_datetime  timestamp,
  passenger_count        bigint,
  trip_distance          double,
  ratecodeid             bigint,
  store_and_fwd_flag     string,
  pulocationid           int,
  dolocationid           int,
  payment_type           bigint,
  fare_amount            double,
  extra                  double,
  mta_tax                double,
  tip_amount             double,
  tolls_amount           double,
  improvement_surcharge  double,
  total_amount           double,
  congestion_surcharge   double,
  airport_fee            double
)
PARTITIONED BY (year string, month string)
STORED AS PARQUET
LOCATION 's3://TU-BUCKET/raw/tlc_trips/';

MSCK REPAIR TABLE delab_p01.raw_tlc_trips;

SHOW PARTITIONS delab_p01.raw_tlc_trips;
