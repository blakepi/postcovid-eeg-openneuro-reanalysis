"""Audit ds007823 feature readiness for later modeling review."""

# ruff: noqa: E501,I001,F401

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import resolve_project_path  # noqa: E402
from postcovid_eeg.feature_readiness import (  # noqa: E402
    classify_feature_family_readiness,
    flag_pooled_feature_outliers,
    summarize_feature_availability,
    summarize_feature_missingness,
    summarize_feature_ranges_pooled,
)
from postcovid_eeg.modeling_reporting import NO_INFERENCE_SENTENCE, markdown_table  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def _write(frame: pd.DataFrame, path: str) -> None:
    output = resolve_project_path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)


def main() -> int:
    candidate = pd.read_csv(resolve_project_path("results/tables/phase4b_ds007823_model_candidate_features_long.csv"))
    availability = summarize_feature_availability(candidate)
    missingness = summarize_feature_missingness(candidate)
    ranges = summarize_feature_ranges_pooled(candidate)
    outliers = flag_pooled_feature_outliers(candidate)
    ranges = ranges.merge(outliers[["condition", "region", "feature_family", "feature_name", "pooled_outlier_rows", "pooled_outlier_rule"]], on=["condition", "region", "feature_family", "feature_name"], how="left")
    readiness = classify_feature_family_readiness(candidate)
    _write(availability, "results/tables/phase4b_ds007823_feature_availability_for_modeling.csv")
    _write(missingness, "results/tables/phase4b_ds007823_feature_missingness_for_modeling.csv")
    _write(ranges, "results/tables/phase4b_ds007823_pooled_feature_range_audit.csv")
    _write(readiness, "results/tables/phase4b_ds007823_feature_family_readiness.csv")
    report = resolve_project_path("results/reports/phase4b_ds007823_feature_readiness_report.md")
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(
        "# Phase 4B ds007823 Feature Readiness Report\n\n"
        + NO_INFERENCE_SENTENCE
        + "\n\nFeature availability, missingness, pooled ranges, and pooled outlier flags were audited without group feature-value summaries.\n\n"
        + markdown_table(readiness, 40)
        + "\n",
        encoding="utf-8",
    )
    provenance = make_provenance_record(
        "scripts/27_audit_ds007823_feature_readiness_for_modeling.py",
        ["results/tables/phase4b_ds007823_model_candidate_features_long.csv"],
        {"candidate_rows": len(candidate), "feature_readiness_rows": len(readiness), "inference_enabled": False},
    )
    write_provenance_json(provenance, resolve_project_path("results/logs/phase4b_feature_readiness_provenance.json"))
    print(f"Phase 4B feature readiness audited: rows={len(readiness)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
