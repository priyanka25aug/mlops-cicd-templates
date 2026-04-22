#!/usr/bin/env python3
"""Logs every deployment event. Writes to BigQuery in live mode, JSONL locally in mock mode."""
import os
import json
import uuid
import argparse
from datetime import datetime, timezone

MOCK_MODE = os.getenv("MOCK_MODE", "true").lower() == "true"
LOCAL_LOG = "deployment_audit.jsonl"


def log_event(event_type: str, stage: str, metadata: dict = None) -> str:
    event_id = str(uuid.uuid4())
    record = {
        "event_id": event_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event_type": event_type,
        "stage": stage,
        "metadata": metadata or {},
    }

    if MOCK_MODE:
        with open(LOCAL_LOG, "a") as f:
            f.write(json.dumps(record) + "\n")
        print(f"[MOCK] Audit event logged: {event_id}")
        print(json.dumps(record, indent=2))
        return event_id

    from google.cloud import bigquery
    bq = bigquery.Client()
    dataset = os.getenv("BQ_DATASET", "mlops_audit")
    table_id = f"{bq.project}.{dataset}.deployment_events"
    errors = bq.insert_rows_json(table_id, [record])
    if errors:
        raise RuntimeError(f"BigQuery insert failed: {errors}")
    print(f"Logged to BigQuery: {event_id}")
    return event_id


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--event", default="deploy")
    parser.add_argument("--stage", default="canary")
    parser.add_argument("--model-uri", default="projects/mock/models/1")
    args = parser.parse_args()
    log_event(args.event, args.stage, {"model_uri": args.model_uri})
