"""Validate the human-approved ds007823 Phase 3B semantic lock."""

# ruff: noqa: E501,I001,F401

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_semantics import (  # noqa: E402
    SemanticLockError,
    check_phase3b_permissions,
    load_ds007823_semantic_lock,
    semantic_lock_audit_row,
    semantic_lock_hash,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def _write_approval_record(row: dict) -> None:
    output = resolve_project_path("docs/phase_3b_semantic_lock_approval_record.md")
    output.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Phase 3B ds007823 Semantic Lock Approval Record",
        "",
        f"- Status: `{row['status']}`",
        f"- Approved by: `{row['approved_by']}`",
        f"- Approval date: `{row['approval_date']}`",
        f"- Semantic lock hash: `{row['semantic_lock_hash']}`",
        "- Group mapping: `Control -> control`, `Covid -> covid`",
        f"- Eyes closed labels: `{row['eyes_closed_labels']}`",
        f"- Eyes open labels: `{row['eyes_open_labels']}`",
        f"- Recovery approved: `{row['recovery_approved']}`",
        f"- Raw download allowed: `{row['raw_download_allowed']}`",
        f"- Preprocessing allowed: `{row['preprocessing_allowed']}`",
        f"- Feature extraction allowed: `{row['feature_extraction_allowed']}`",
        f"- Inferential statistics allowed: `{row['inferential_statistics_allowed']}`",
        f"- ds007605 processing allowed: `{row['ds007605_processing_allowed']}`",
        f"- Cross-dataset convergence allowed: `{row['cross_dataset_convergence_allowed']}`",
        "",
        "This approval permits ds007823 technical full-cohort processing only. It does not permit inferential statistics, biological interpretation, ds007605 processing, recovery feature extraction, or symptom/severity modeling.",
    ]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    lock = load_ds007823_semantic_lock()
    row = semantic_lock_audit_row(lock)
    errors = []
    if lock.get("status") != "human_approved":
        errors.append("status must be human_approved for post-approval Phase 3B.")
    for action in ["raw_download", "preprocessing", "feature_extraction"]:
        try:
            check_phase3b_permissions(lock, action)
        except SemanticLockError as exc:
            errors.append(str(exc))
    if row["inferential_statistics_allowed"]:
        errors.append("Inferential statistics must be false.")
    if row["ds007605_processing_allowed"]:
        errors.append("ds007605 processing must be false.")
    if row["cross_dataset_convergence_allowed"]:
        errors.append("Cross-dataset convergence must be false.")
    row["validation_status"] = "failed" if errors else "passed"
    row["validation_errors"] = "; ".join(errors)
    output = resolve_project_path("results/tables/phase3b_ds007823_semantic_lock_validation.csv")
    output.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([row]).to_csv(output, index=False)
    _write_approval_record(row)
    provenance = make_provenance_record(
        "scripts/12_validate_ds007823_semantic_lock.py",
        ["config/ds007823_semantic_lock.yaml"],
        {
            "semantic_lock_status": str(lock.get("status")),
            "semantic_lock_hash": semantic_lock_hash(lock),
            "validation_status": row["validation_status"],
        },
    )
    write_provenance_json(
        provenance,
        resolve_project_path("results/logs/phase3b_ds007823_semantic_lock_validation_provenance.json"),
    )
    print(f"Semantic lock status: {lock.get('status')}")
    print(f"Semantic lock hash: {semantic_lock_hash(lock)}")
    if errors:
        print("Semantic validation failed: " + "; ".join(errors))
        return 1
    print("Semantic validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

