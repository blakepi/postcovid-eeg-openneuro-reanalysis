"""One-shot input artifact audit helpers."""

# ruff: noqa: E501,I001

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd


REQUIRED_INPUTS = [
    "docs/phase_5a_ds007823_postapproval_completion_report.md",
    "docs/phase_5a_ds007823_results_review_packet.md",
    "docs/phase_5b_ds007823_statistical_review_completion_report.md",
    "docs/phase_5b_ds007823_human_statistical_review_packet.md",
    "docs/phase_6_ds007823_interpretation_or_revision_recommendation.md",
    "results/tables/phase5a_ds007823_fdr_results.csv",
    "results/tables/phase5a_ds007823_model_diagnostics.csv",
    "results/tables/phase5b_ds007823_diagnostic_summary.csv",
    "results/tables/phase5b_ds007823_robustness_classification.csv",
    "results/tables/phase5b_ds007823_interpretation_readiness.csv",
    "results/tables/phase4b_ds007823_model_candidate_features_long.csv",
    "results/tables/phase4a_ds007823_analytic_readiness_table.csv",
    "results/tables/phase3b_ds007823_full_preprocessing_qc.csv",
    "config/ds007823_modeling_lock.yaml",
    "config/ds007823_phase5a_inference.yaml",
    "config/ds007823_phase5b_statistical_review.yaml",
]


def audit_inputs(paths: list[str] | None = None) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for raw_path in paths or REQUIRED_INPUTS:
        path = Path(raw_path)
        row: dict[str, Any] = {"path": raw_path, "exists": path.exists(), "kind": path.suffix.lower().lstrip(".") or "directory", "rows": None, "columns": None, "status": "pass" if path.exists() else "fail", "notes": ""}
        if path.exists() and path.suffix.lower() == ".csv":
            try:
                frame = pd.read_csv(path)
                row["rows"] = len(frame)
                row["columns"] = len(frame.columns)
                if "dataset" in frame.columns and frame["dataset"].astype(str).str.contains("ds007605", case=False).any() and "phase5a" in raw_path:
                    row["status"] = "fail"
                    row["notes"] = "Forbidden ds007605 row in ds007823 Phase 5A output."
                if "condition" in frame.columns and frame["condition"].astype(str).str.contains("recovery", case=False).any() and "phase5" in raw_path:
                    row["status"] = "fail"
                    row["notes"] = "Forbidden recovery row in Phase 5 output."
                if "feature_name" in frame.columns and frame["feature_name"].astype(str).str.contains("aperiodic|proxy", case=False, regex=True).any() and "phase5a" in raw_path:
                    row["status"] = "fail"
                    row["notes"] = "Forbidden aperiodic/proxy row in modeled Phase 5A output."
            except Exception as exc:  # noqa: BLE001
                row["status"] = "fail"
                row["notes"] = str(exc)
        rows.append(row)
    return pd.DataFrame(rows)


def summarize_artifact_audit(audit: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"metric": "required_artifacts", "value": len(audit), "notes": "One-shot startup inputs"},
            {"metric": "missing_or_failed", "value": int(audit["status"].eq("fail").sum()), "notes": "Hard blocker if nonzero"},
            {"metric": "phase5b_diagnostic_issue", "value": "QC-adjusted tier condition-number/influence instability", "notes": "Resolved by reduced-model review"},
        ]
    )
