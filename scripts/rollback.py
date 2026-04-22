#!/usr/bin/env python3
"""Rolls back to the previous stable model version in Vertex AI Model Registry."""
import os
import json
import argparse
from datetime import datetime, timezone

MOCK_MODE = os.getenv("MOCK_MODE", "true").lower() == "true"


def rollback(project_id: str, model_display_name: str, endpoint_id: str) -> dict:
    timestamp = datetime.now(timezone.utc).isoformat()

    if MOCK_MODE:
        result = {
            "action": "rollback",
            "project_id": project_id,
            "model": model_display_name,
            "rolled_back_to": "v2 (previous stable)",
            "endpoint_id": endpoint_id,
            "timestamp": timestamp,
            "status": "success",
        }
        print(f"[MOCK] Rollback executed: {json.dumps(result, indent=2)}")
        return result

    from google.cloud import aiplatform
    aiplatform.init(project=project_id)
    models = aiplatform.Model.list(filter=f'display_name="{model_display_name}"')
    models_sorted = sorted(models, key=lambda m: m.create_time, reverse=True)
    if len(models_sorted) < 2:
        raise ValueError("No previous model version to roll back to")

    previous_model = models_sorted[1]
    endpoint = aiplatform.Endpoint(endpoint_id)
    endpoint.deploy(model=previous_model, traffic_split={"0": 100})
    return {
        "action": "rollback",
        "rolled_back_to": previous_model.resource_name,
        "timestamp": timestamp,
        "status": "success",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-id", default="mock-project")
    parser.add_argument("--model-name", default="financial-classifier")
    parser.add_argument("--endpoint-id", default="mock-endpoint-123")
    args = parser.parse_args()
    rollback(args.project_id, args.model_name, args.endpoint_id)
