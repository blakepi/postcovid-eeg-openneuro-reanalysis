"""Audit ds007823 Phase 3B outputs without running inference."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_semantics import load_ds007823_semantic_lock  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def _write(path: str | Path, text: str) -> None:
    output = resolve_project_path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8")


def main() -> int:
    _ = load_yaml(ROOT / "config" / "ds007823_full_preprocessing.yaml")
    lock = load_ds007823_semantic_lock()
    blocked = lock.get("status") != "approved"
    attrition = pd.DataFrame(
        [
            {
                "dataset": "ds007823",
                "audit_dimension": "semantic_lock",
                "audit_value": str(lock.get("status")),
                "rows": 0,
                "subjects": 0,
                "pass_rows": 0,
                "median_effective_clean_seconds": pd.NA,
                "median_rejected_epoch_fraction": pd.NA,
                "notes": "Technical QC attrition only; not a biological or clinical comparison.",
            }
        ]
    )
    missingness = pd.DataFrame(
        [
            {
                "dataset": "ds007823",
                "feature_name": "",
                "missing_rows": 0,
                "notes": "Feature extraction blocked pending semantic lock." if blocked else "",
            }
        ]
    )
    clean = pd.DataFrame(
        [
            {
                "dataset": "ds007823",
                "audit_status": "blocked_semantic_lock" if blocked else "pending_full_outputs",
                "notes": "No Phase 3B clean seconds were computed while semantic lock is pending.",
            }
        ]
    )
    attrition_path = "results/tables/phase3b_ds007823_qc_attrition_audit.csv"
    missingness_path = "results/tables/phase3b_ds007823_feature_missingness.csv"
    clean_path = "results/tables/phase3b_ds007823_clean_seconds_audit.csv"
    attrition.to_csv(resolve_project_path(attrition_path), index=False)
    missingness.to_csv(resolve_project_path(missingness_path), index=False)
    clean.to_csv(resolve_project_path(clean_path), index=False)
    _write(
        "results/reports/phase3b_ds007823_qc_report.md",
        "# Phase 3B ds007823 QC Report\n\n"
        "Technical QC attrition only; not a biological or clinical comparison.\n\n"
        "Full-cohort QC is blocked pending semantic-lock approval.\n",
    )
    _write(
        "results/reports/phase3b_ds007823_feature_readiness_report.md",
        "# Phase 3B ds007823 Feature Readiness Report\n\n"
        "Feature extraction is blocked pending semantic-lock approval. No group statistics "
        "or scientific EEG claims were produced.\n",
    )
    provenance = make_provenance_record(
        "scripts/17_audit_ds007823_phase3b_outputs.py",
        ["config/ds007823_full_preprocessing.yaml", "config/ds007823_semantic_lock.yaml"],
        {"semantic_lock_status": str(lock.get("status")), "blocked": blocked},
    )
    write_provenance_json(
        provenance,
        resolve_project_path("results/logs/phase3b_ds007823_output_audit_provenance.json"),
    )
    print("Phase 3B blocked-output audit written.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
