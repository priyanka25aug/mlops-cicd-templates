#!/usr/bin/env python3
"""
Shadow deployment: runs the new model alongside production and compares outputs.
New model receives traffic but responses are not served to end users.
"""
import os
import json
import random
import argparse
from datetime import datetime, timezone

MOCK_MODE = os.getenv("MOCK_MODE", "true").lower() == "true"

SAMPLE_INPUTS = [
    "Q3 earnings call: revenue beat by 5%, EPS guidance raised.",
    "Credit risk alert: counterparty limit exceeded.",
    "SEC filing: material adverse risk factors disclosed.",
    "Trade confirmation: CUSIP 12345, settlement T+2.",
    "What is the capital adequacy ratio?",
]


def shadow_compare(prod_model_uri: str, new_model_uri: str, n_samples: int = 5) -> dict:
    results = []
    agreement = 0

    for i, text in enumerate(SAMPLE_INPUTS[:n_samples]):
        if MOCK_MODE:
            prod_output = f"[PROD] Classification: document_type_{i % 3}"
            new_output = f"[NEW]  Classification: document_type_{i % 3}"
            agreed = random.random() > 0.2
        else:
            raise NotImplementedError("Live shadow deploy requires GCP credentials")

        if agreed:
            agreement += 1
        results.append({
            "input": text[:60],
            "prod_output": prod_output,
            "new_output": new_output,
            "agreed": agreed,
        })

    agreement_rate = agreement / n_samples
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "samples_compared": n_samples,
        "agreement_rate": agreement_rate,
        "promote_recommended": agreement_rate >= 0.8,
        "results": results,
    }
    print(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prod-model", default="projects/mock/models/prod")
    parser.add_argument("--new-model", default="projects/mock/models/candidate")
    parser.add_argument("--samples", type=int, default=5)
    args = parser.parse_args()
    shadow_compare(args.prod_model, args.new_model, args.samples)
