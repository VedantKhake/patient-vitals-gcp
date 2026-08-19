from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    project_id: str = os.getenv("GCP_PROJECT_ID", "your-gcp-project")
    region: str = os.getenv("GCP_REGION", "us-central1")
    pubsub_topic: str = os.getenv("PUBSUB_TOPIC", "patient-vitals")
    pubsub_subscription: str = os.getenv("PUBSUB_SUBSCRIPTION", "patient-vitals-dataflow")
    dataset: str = os.getenv("BQ_DATASET", "healthcare")
    bronze_table: str = os.getenv("BQ_BRONZE_TABLE", "patient_vitals_bronze")
    silver_table: str = os.getenv("BQ_SILVER_TABLE", "patient_vitals_silver")
    gold_table: str = os.getenv("BQ_GOLD_TABLE", "patient_vitals_gold")
    bucket: str = os.getenv("GCS_BUCKET", "your-patient-vitals-bucket")
    simulator_interval_seconds: float = float(os.getenv("SIMULATOR_INTERVAL_SECONDS", "1"))

    @property
    def topic_path(self) -> str:
        return f"projects/{self.project_id}/topics/{self.pubsub_topic}"

    def bq_table(self, table: str) -> str:
        return f"{self.project_id}:{self.dataset}.{table}"


settings = Settings()
