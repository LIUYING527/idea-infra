"""Synthetic threshold classification demo, not a VLN result."""
import argparse
import json
import os
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--threshold", type=float, required=True)
args = parser.parse_args()
scores = [0.1, 0.2, 0.35, 0.45, 0.55, 0.65, 0.8, 0.9]
labels = [0, 0, 0, 0, 1, 1, 1, 1]
correct = sum(int(score >= args.threshold) == label for score, label in zip(scores, labels))
metrics = {"accuracy": correct / len(labels), "samples": len(labels)}
(Path(os.environ["IDEA_RUN_DIR"]) / "metrics.json").write_text(json.dumps(metrics), encoding="utf-8")
print(json.dumps(metrics))
