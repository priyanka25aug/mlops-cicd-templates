#!/usr/bin/env python3
"""Shadow → canary → full rollout deployment pipeline."""
import os
import json
import argparse
from datetime import datetime, timezone

MOCK_MODE = os.getenv("MOCK_MODE", "true").lower() == "true"

STAGES = {
    "shadow": 0,
    "canary": 10,
    "partial": 50,
    "full": 100,
}


def deploy(model_uri: str, endpoint_id: str, stage: str, traffic_split: int = None) -> dict:
    split = traffic_split if traffic_split is not None else STAGES.get(stage, 10)
    timestamp = datetime.now(timezone.utc).isoformat()

    if MOCK_MODE:
        result = {
            "status": "deployed",
            "stage": stage,
            "traffic_split": split,
            "model_uri": model_uri,
            "endpoint_id": endpoint_id,
            "timestamp": timestamp,
        }
        print(f"[MOCK] Deployed to {stage} with {split}% traffic: {json.dumps(result, indent=2)}")
        return result

    from google.cloud import aiplatform
    endpoint = aiplatform.Endpoint(endpoint_id)
    endpoint.deploy(
        model=aiplatform.Model(model_uri),
        traffic_split={"0": 100 - split, endpoint_id: split},
    )
    return {"status": "deployed", "stage": stage, "traffic_split": split}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-uri", default="projects/mock/models/1")
    parser.add_argument("--endpoint-id", default="mock-endpoint-123")
    parser.add_argument("--stage", choices=list(STAGES.keys()), default="canary")
    parser.add_argument("--traffic-split", type=int, default=None)
    args = parser.parse_args()
    deploy(args.model_uri, args.endpoint_id, args.stage, args.traffic_split)
