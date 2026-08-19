CREATE OR REPLACE VIEW `${PROJECT_ID}.healthcare.patient_vitals_latest` AS
SELECT * EXCEPT(rn)
FROM (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY patient_id ORDER BY event_ts DESC) AS rn
  FROM `${PROJECT_ID}.healthcare.patient_vitals_silver`
)
WHERE rn = 1;

CREATE OR REPLACE VIEW `${PROJECT_ID}.healthcare.patient_alert_summary_5m` AS
SELECT
  TIMESTAMP_BUCKET(event_ts, INTERVAL 5 MINUTE) AS window_start,
  alert_level,
  COUNT(*) AS event_count,
  COUNT(DISTINCT patient_id) AS patient_count,
  AVG(heart_rate) AS avg_heart_rate,
  AVG(oxygen_saturation) AS avg_oxygen_saturation,
  AVG(temperature_c) AS avg_temperature_c
FROM `${PROJECT_ID}.healthcare.patient_vitals_silver`
GROUP BY window_start, alert_level;
