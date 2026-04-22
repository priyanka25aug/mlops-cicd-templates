#!/usr/bin/env python3
"""CI/CD evaluation script — run by GitHub Actions to gate deployments."""
import os
import sys
import json
import argparse
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from pipelines.eval_pipeline import evaluate_model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", default="ci", choices=["ci", "shadow"])
    parser.add_argument("--model-uri", default="projects/mock/models/candidate")
    parser.add_argument("--eval-dataset", default="gs://mock-bucket/eval")
    parser.add_argument("--threshold", type=float, default=0.85)
    args = parser.parse_args()

    print(f"Running evaluation (mode={args.mode}, threshold={args.threshold})")
    result = evaluate_model(args.model_uri, args.eval_dataset, args.threshold)

    with open("evaluation_report.md", "w") as f:
        f.write(f"# Evaluation Report\n\n")
        f.write(f"Mode: {args.mode}\n\n")
        f.write(f"| Metric | Value |\n|--------|-------|\n")
        for k, v in result["metrics"].items():
            f.write(f"| {k} | {v:.4f} |\n")
        f.write(f"\n**Gate Passed: {result['passed']}**\n")

    print(f"Gate result: {'PASS' if result['passed'] else 'FAIL'}")
    sys.exit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
