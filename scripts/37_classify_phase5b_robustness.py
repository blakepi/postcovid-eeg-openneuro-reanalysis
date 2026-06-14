"""Classify Phase 5B robustness and interpretation readiness."""

# ruff: noqa: E501,I001

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.phase5b_classification import classify_phase5b_results  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402

CONFIG_PATH = "config/ds007823_phase5b_statistical_review.yaml"


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    review = pd.read_csv(resolve_project_path(config["outputs"]["result_review_table"]))
    sensitivity = pd.read_csv(resolve_project_path(config["outputs"]["sensitivity_results"]))
    classification, readiness = classify_phase5b_results(review, sensitivity)
    for frame, path in [(classification, config["outputs"]["robustness_classification"]), (readiness, config["outputs"]["interpretation_readiness"])]:
        output = resolve_project_path(path)
        output.parent.mkdir(parents=True, exist_ok=True)
        frame.to_csv(output, index=False)
    provenance = make_provenance_record("scripts/37_classify_phase5b_robustness.py", [CONFIG_PATH, config["outputs"]["result_review_table"], config["outputs"]["sensitivity_results"]], {"classification_rows": len(classification), "readiness_rows": len(readiness)})
    write_provenance_json(provenance, resolve_project_path("results/logs/phase5b_classification_provenance.json"))
    print(f"Phase 5B robustness classification complete: rows={len(classification)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
