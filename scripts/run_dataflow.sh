#!/usr/bin/env bash
set -euo pipefail
: "${GCP_PROJECT_ID:?Set GCP_PROJECT_ID}"
: "${GCS_BUCKET:?Set GCS_BUCKET}"
GCP_REGION="${GCP_REGION:-us-central1}"
PUBSUB_SUBSCRIPTION="${PUBSUB_SUBSCRIPTION:-patient-vitals-dataflow}"
BQ_DATASET="${BQ_DATASET:-healthcare}"

python src/pipeline.py \
  --runner DataflowRunner \
  --project "$GCP_PROJECT_ID" \
  --region "$GCP_REGION" \
  --temp_location "gs://$GCS_BUCKET/temp" \
  --staging_location "gs://$GCS_BUCKET/staging" \
  --input_subscription "projects/$GCP_PROJECT_ID/subscriptions/$PUBSUB_SUBSCRIPTION" \
  --output_table "$GCP_PROJECT_ID:$BQ_DATASET.patient_vitals_silver" \
  --deadletter_table "$GCP_PROJECT_ID:$BQ_DATASET.patient_vitals_deadletter" \
  --requirements_file requirements.txt \
  --streaming
