#!/usr/bin/env bash
set -euo pipefail

: "${GCP_PROJECT_ID:?Set GCP_PROJECT_ID}"
: "${GCS_BUCKET:?Set GCS_BUCKET}"
GCP_REGION="${GCP_REGION:-us-central1}"
PUBSUB_TOPIC="${PUBSUB_TOPIC:-patient-vitals}"
PUBSUB_SUBSCRIPTION="${PUBSUB_SUBSCRIPTION:-patient-vitals-dataflow}"
BQ_DATASET="${BQ_DATASET:-healthcare}"

gcloud config set project "$GCP_PROJECT_ID"
gcloud services enable pubsub.googleapis.com dataflow.googleapis.com bigquery.googleapis.com storage.googleapis.com compute.googleapis.com

gcloud pubsub topics create "$PUBSUB_TOPIC" 2>/dev/null || true
gcloud pubsub subscriptions create "$PUBSUB_SUBSCRIPTION" --topic="$PUBSUB_TOPIC" 2>/dev/null || true
bq --location=US mk --dataset "$GCP_PROJECT_ID:$BQ_DATASET" 2>/dev/null || true
gcloud storage buckets create "gs://$GCS_BUCKET" --location="$GCP_REGION" 2>/dev/null || true

echo "GCP resources are ready."
