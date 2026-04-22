#!/usr/bin/env python3
"""Vertex AI evaluation pipeline."""
import os
import json
import argparse

MOCK_MODE = os.getenv("MOCK_MODE", "true").lower() == "true"


def evaluate_model(model_uri: str, eval_dataset_uri: str, threshold: float = 0.85) -> dict:
    if MOCK_MODE:
        metrics = {"accuracy": 0.91, "precision": 0.89, "recall": 0.93, "f1": 0.91}
        passed = metrics["accuracy"] >= threshold
        print(f"[MOCK] Evaluation metrics: {metrics}")
        print(f"[MOCK] Gate passed: {passed} (threshold={threshold})")
        return {"metrics": metrics, "passed": passed, "model_uri": model_uri}

    try:
        from google.cloud import aiplatform
        job = aiplatform.ModelEvaluationJob.create(
            model=model_uri,
            display_name="eval-job",
            prediction_type="classification",
            target_field_name="label",
            gcs_source_uris=[eval_dataset_uri],
        )
        job.wait()
        metrics = job.metrics
        passed = metrics.get("auRoc", 0) >= threshold
        return {"metrics": metrics, "passed": passed, "model_uri": model_uri}
    except Exception as e:
        print(f"Evaluation failed: {e}")
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-uri", default="projects/mock/models/1")
    parser.add_argument("--eval-dataset", default="gs://mock-bucket/eval")
    parser.add_argument("--threshold", type=float, default=0.85)
    args = parser.parse_args()
    result = evaluate_model(args.model_uri, args.eval_dataset, args.threshold)
    print(json.dumps(result, indent=2))
