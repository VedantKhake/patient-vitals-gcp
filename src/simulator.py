from __future__ import annotations

import argparse
import json
import time

from google.cloud import pubsub_v1

from config import settings
from vitals import generate_vitals


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish synthetic patient vitals to Google Cloud Pub/Sub")
    parser.add_argument("--count", type=int, default=0, help="Events to publish; 0 means run continuously")
    parser.add_argument("--interval", type=float, default=settings.simulator_interval_seconds)
    args = parser.parse_args()

    publisher = pubsub_v1.PublisherClient()
    topic_path = publisher.topic_path(settings.project_id, settings.pubsub_topic)
    sent = 0
    print(f"Publishing synthetic vitals to {topic_path}")

    try:
        while args.count == 0 or sent < args.count:
            event = generate_vitals().to_dict()
            future = publisher.publish(topic_path, json.dumps(event).encode("utf-8"), event_type="patient_vitals")
            message_id = future.result(timeout=30)
            sent += 1
            print(f"{message_id}: {event}")
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nStopped simulator.")


if __name__ == "__main__":
    main()
