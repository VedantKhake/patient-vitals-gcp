# Real-Time Patient Vitals Monitoring System on GCP

A GitHub-ready end-to-end healthcare data engineering project inspired by the referenced tutorial. It generates synthetic patient vital events, streams them through Google Cloud Pub/Sub, processes and enriches them using Apache Beam on Dataflow, and stores analytics-ready data in BigQuery.

> **Demo only:** all patient data is synthetic. Alert thresholds are illustrative and must not be used for clinical decisions.

## Architecture

```text
Python Patient Simulator
        |
        v
 Google Cloud Pub/Sub
        |
        v
 Apache Beam / Dataflow
   |              |
   | valid        | invalid
   v              v
BigQuery Silver   BigQuery Dead Letter
   |
   v
BigQuery Gold Views
   |
   v
Looker Studio / BI dashboard (optional)
```

## Features

- Synthetic patient telemetry: heart rate, blood pressure, SpO2, temperature, respiratory rate
- Real-time Pub/Sub ingestion
- Apache Beam streaming pipeline deployable on Dataflow
- Validation and dead-letter handling
- Rule-based NORMAL / WARNING / CRITICAL enrichment
- Partitioned and clustered BigQuery design
- Gold-layer analytical views for latest patient status and 5-minute alert summaries
- Automated GCP bootstrap script
- Unit tests and GitHub Actions CI
- Environment-driven configuration; no credentials committed

## Repository

```text
.
├── .github/workflows/ci.yml
├── scripts/
│   ├── run_dataflow.sh
│   └── setup_gcp.sh
├── sql/
│   ├── create_tables.sql
│   └── gold_views.sql
├── src/
│   ├── config.py
│   ├── pipeline.py
│   ├── rules.py
│   ├── simulator.py
│   └── vitals.py
├── tests/test_rules.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Prerequisites

- Python 3.11+
- Google Cloud project with billing enabled
- `gcloud` CLI and `bq` CLI
- Application Default Credentials (`gcloud auth application-default login`)

## 1. Clone and install

```bash
git clone <YOUR-GITHUB-REPO-URL>
cd patient-vitals-gcp
python -m venv .venv
source .venv/bin/activate   # Windows Git Bash: source .venv/Scripts/activate
pip install -r requirements.txt
```

## 2. Configure

```bash
cp .env.example .env
```

Set your project and a globally unique bucket name. Then export the variables before running shell scripts:

```bash
export GCP_PROJECT_ID="your-project-id"
export GCS_BUCKET="your-unique-patient-vitals-bucket"
export GCP_REGION="us-central1"
```

On Windows PowerShell, use `$env:GCP_PROJECT_ID="..."` instead.

## 3. Create GCP resources

```bash
./scripts/setup_gcp.sh
```

Create the BigQuery tables by replacing `${PROJECT_ID}` in `sql/create_tables.sql` and running it in the BigQuery console, or execute:

```bash
sed "s/\${PROJECT_ID}/$GCP_PROJECT_ID/g" sql/create_tables.sql | bq query --use_legacy_sql=false
```

## 4. Start the Dataflow streaming pipeline

```bash
./scripts/run_dataflow.sh
```

For a cheaper local Beam run while developing, use a Pub/Sub subscription with DirectRunner:

```bash
python src/pipeline.py \
  --runner DirectRunner \
  --input_subscription "projects/$GCP_PROJECT_ID/subscriptions/patient-vitals-dataflow" \
  --output_table "$GCP_PROJECT_ID:healthcare.patient_vitals_silver"
```

## 5. Publish synthetic patient data

In another terminal:

```bash
export GCP_PROJECT_ID="your-project-id"
python src/simulator.py --count 100 --interval 0.5
```

Omit `--count` to stream continuously.

## 6. Create Gold analytics views

```bash
sed "s/\${PROJECT_ID}/$GCP_PROJECT_ID/g" sql/gold_views.sql | bq query --use_legacy_sql=false
```

Try:

```sql
SELECT *
FROM `YOUR_PROJECT.healthcare.patient_vitals_latest`
WHERE alert_level IN ('WARNING', 'CRITICAL')
ORDER BY event_ts DESC;
```

## Run tests

```bash
pytest -q
```

## Suggested dashboard

Connect Looker Studio to BigQuery and add:

- Current patients by alert level
- Critical events over time
- Average heart rate / SpO2 / temperature
- Latest patient status table
- 5-minute alert trend using `patient_alert_summary_5m`

## Security / production improvements

For a production healthcare workload, add IAM least privilege, encryption controls, Secret Manager, VPC Service Controls, audit logging, schema contracts, replay/idempotency, monitoring/alerting, data retention policies, and appropriate HIPAA compliance controls. This sample intentionally contains no real PHI.

## Resume-ready project description

**Real-Time Patient Vitals Monitoring — GCP, Pub/Sub, Dataflow, Apache Beam, BigQuery, Python**  
Built an end-to-end streaming data pipeline that ingests synthetic healthcare telemetry through Pub/Sub, validates and enriches events with Apache Beam on Dataflow, routes malformed messages to a dead-letter table, and delivers partitioned BigQuery datasets and near-real-time analytical views for patient alert monitoring.

## License

MIT
