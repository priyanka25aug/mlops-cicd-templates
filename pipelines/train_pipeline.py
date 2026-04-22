#!/usr/bin/env python3
"""
Vertex AI training pipeline using KFP SDK.
Run in mock mode (MOCK_MODE=true) without GCP credentials.
"""
import os
import json
import argparse
from datetime import datetime, timezone


MOCK_MODE = os.getenv("MOCK_MODE", "true").lower() == "true"


def train_component(
    project_id: str,
    dataset_uri: str,
    model_output_uri: str,
    hyperparams: dict,
) -> dict:
    """Trains a model. In mock mode, returns a fake model artifact URI."""
    if MOCK_MODE:
        model_uri = f"{model_output_uri}/mock_model_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
        print(f"[MOCK] Trained model saved to: {model_uri}")
        return {
            "model_uri": model_uri,
            "training_accuracy": 0.91,
            "training_loss": 0.12,
            "hyperparams": hyperparams,
        }
    try:
        from google.cloud import aiplatform
        aiplatform.init(project=project_id)
        job = aiplatform.CustomTrainingJob(
            display_name=f"train-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}",
            script_path="train.py",
            container_uri="gcr.io/cloud-aiplatform/training/tf-cpu.2-11:latest",
            model_serving_container_image_uri="gcr.io/cloud-aiplatform/prediction/tf2-cpu.2-11:latest",
        )
        model = job.run(
            dataset=dataset_uri,
            model_display_name="trained-model",
            args=[f"--{k}={v}" for k, v in hyperparams.items()],
        )
        return {"model_uri": model.resource_name, "hyperparams": hyperparams}
    except Exception as e:
        print(f"Training failed: {e}")
        raise


def run_pipeline(project_id: str, dataset_uri: str, output_uri: str):
    hyperparams = {"learning_rate": 0.001, "epochs": 10, "batch_size": 32}
    print(f"Starting training pipeline (mock={MOCK_MODE})")
    print(f"  Project: {project_id}")
    print(f"  Dataset: {dataset_uri}")
    result = train_component(project_id, dataset_uri, output_uri, hyperparams)
    print(f"Training complete: {json.dumps(result, indent=2)}")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-id", default="mock-project")
    parser.add_argument("--dataset-uri", default="gs://mock-bucket/dataset")
    parser.add_argument("--output-uri", default="gs://mock-bucket/models")
    args = parser.parse_args()
    run_pipeline(args.project_id, args.dataset_uri, args.output_uri)
