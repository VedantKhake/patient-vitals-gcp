CREATE SCHEMA IF NOT EXISTS `${PROJECT_ID}.healthcare` OPTIONS(location="US");

CREATE TABLE IF NOT EXISTS `${PROJECT_ID}.healthcare.patient_vitals_silver` (
  event_id STRING NOT NULL,
  patient_id STRING NOT NULL,
  event_ts TIMESTAMP NOT NULL,
  heart_rate INT64,
  systolic_bp INT64,
  diastolic_bp INT64,
  oxygen_saturation FLOAT64,
  temperature_c FLOAT64,
  respiratory_rate INT64,
  alert_level STRING,
  alert_reasons STRING,
  processed_at TIMESTAMP
)
PARTITION BY DATE(event_ts)
CLUSTER BY patient_id, alert_level;

CREATE TABLE IF NOT EXISTS `${PROJECT_ID}.healthcare.patient_vitals_deadletter` (
  raw_payload STRING,
  error STRING,
  ingested_at TIMESTAMP
)
PARTITION BY DATE(ingested_at);
