from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone

import apache_beam as beam
from apache_beam.options.pipeline_options import PipelineOptions, StandardOptions

from config import settings
from rules import classify_alert


class ParseAndValidate(beam.DoFn):
    REQUIRED = {
        "event_id", "patient_id", "event_ts", "heart_rate", "systolic_bp", "diastolic_bp",
        "oxygen_saturation", "temperature_c", "respiratory_rate"
    }

    def process(self, message: bytes):
        try:
            row = json.loads(message.decode("utf-8"))
            missing = self.REQUIRED.difference(row)
            if missing:
                raise ValueError(f"missing fields: {sorted(missing)}")
            yield row
        except Exception as exc:
            yield beam.pvalue.TaggedOutput("deadletter", {
                "raw_payload": message.decode("utf-8", errors="replace"),
                "error": str(exc),
                "ingested_at": datetime.now(timezone.utc).isoformat(),
            })


class EnrichVitals(beam.DoFn):
    def process(self, row: dict):
        severity, reasons = classify_alert(row)
        enriched = dict(row)
        enriched["alert_level"] = severity
        enriched["alert_reasons"] = reasons
        enriched["processed_at"] = datetime.now(timezone.utc).isoformat()
        yield enriched


def run(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_subscription", default=f"projects/{settings.project_id}/subscriptions/{settings.pubsub_subscription}")
    parser.add_argument("--output_table", default=settings.bq_table(settings.silver_table))
    parser.add_argument("--deadletter_table", default=settings.bq_table("patient_vitals_deadletter"))
    known_args, pipeline_args = parser.parse_known_args(argv)

    options = PipelineOptions(pipeline_args, save_main_session=True, streaming=True)
    options.view_as(StandardOptions).streaming = True

    schema = (
        "event_id:STRING,patient_id:STRING,event_ts:TIMESTAMP,heart_rate:INTEGER,"
        "systolic_bp:INTEGER,diastolic_bp:INTEGER,oxygen_saturation:FLOAT,"
        "temperature_c:FLOAT,respiratory_rate:INTEGER,alert_level:STRING,"
        "alert_reasons:STRING,processed_at:TIMESTAMP"
    )
    deadletter_schema = "raw_payload:STRING,error:STRING,ingested_at:TIMESTAMP"

    with beam.Pipeline(options=options) as p:
        parsed = (
            p
            | "Read PubSub" >> beam.io.ReadFromPubSub(subscription=known_args.input_subscription)
            | "Parse+Validate" >> beam.ParDo(ParseAndValidate()).with_outputs("deadletter", main="valid")
        )

        enriched = parsed.valid | "Enrich Alerts" >> beam.ParDo(EnrichVitals())
        bq_rows = enriched | "Serialize reasons" >> beam.Map(
            lambda r: {**r, "alert_reasons": json.dumps(r["alert_reasons"])}
        )

        _ = bq_rows | "Write Silver BQ" >> beam.io.WriteToBigQuery(
            known_args.output_table,
            schema=schema,
            write_disposition=beam.io.BigQueryDisposition.WRITE_APPEND,
            create_disposition=beam.io.BigQueryDisposition.CREATE_IF_NEEDED,
        )

        _ = parsed.deadletter | "Write DLQ BQ" >> beam.io.WriteToBigQuery(
            known_args.deadletter_table,
            schema=deadletter_schema,
            write_disposition=beam.io.BigQueryDisposition.WRITE_APPEND,
            create_disposition=beam.io.BigQueryDisposition.CREATE_IF_NEEDED,
        )


if __name__ == "__main__":
    run()
