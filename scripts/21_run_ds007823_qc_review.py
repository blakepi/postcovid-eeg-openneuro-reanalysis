"""Run Phase 4A ds007823 QC review from Phase 3B outputs."""

# ruff: noqa: E501,E712,I001,F401

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402
from postcovid_eeg.qc_review import (  # noqa: E402
    audit_raw_download_manifest,
    audit_raw_reading,
    identify_problematic_subject_conditions,
    load_phase3b_outputs,
    make_condition_attrition_table,
    make_qc_attrition_summary,
    make_qc_summary_table,
    make_subject_condition_readiness_table,
    validate_clean_time_invariants,
    write_csv,
)

CONFIG_PATH = "config/ds007823_qc_review.yaml"


def _raw_git_status() -> str:
    result = subprocess.run(
        ["git", "status", "--ignored", "--short", "--", "data/raw", "data/interim", "data/processed"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip() if result.stdout.strip() else "unavailable"


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    tables = load_phase3b_outputs(config)
    manifest = tables["raw_download_manifest"]
    raw = tables["raw_reading_audit"]
    qc = tables["preprocessing_qc"]
    thresholds = config["qc_review"]["readiness_thresholds"]
    raw_download_audit = audit_raw_download_manifest(manifest, raw_git_status=_raw_git_status())
    raw_reading_audit = audit_raw_reading(raw)
    clean_audit = validate_clean_time_invariants(qc)
    condition_attrition = make_condition_attrition_table(qc)
    subject_readiness = make_subject_condition_readiness_table(
        qc,
        raw,
        minimum_effective_clean_seconds_primary=float(thresholds["minimum_effective_clean_seconds_primary"]),
        minimum_effective_clean_seconds_relaxed=float(thresholds["minimum_effective_clean_seconds_relaxed"]),
    )
    problematic = identify_problematic_subject_conditions(subject_readiness)
    write_csv(raw_download_audit, "results/tables/phase4a_ds007823_raw_download_audit.csv")
    write_csv(raw_reading_audit, "results/tables/phase4a_ds007823_raw_reading_audit_summary.csv")
    write_csv(condition_attrition, "results/tables/phase4a_ds007823_condition_attrition.csv")
    write_csv(clean_audit, "results/tables/phase4a_ds007823_clean_time_invariant_audit.csv")
    write_csv(make_qc_summary_table(raw, qc, clean_audit), "results/tables/phase4a_ds007823_qc_summary.csv")
    write_csv(subject_readiness, "results/tables/phase4a_ds007823_subject_condition_readiness.csv")
    write_csv(problematic, "results/tables/phase4a_ds007823_problematic_subject_conditions.csv")
    write_csv(make_qc_attrition_summary(qc, ["condition"]), "results/tables/phase4a_ds007823_technical_attrition_by_condition.csv")
    write_csv(make_qc_attrition_summary(qc, ["group_original"]), "results/tables/phase4a_ds007823_technical_attrition_by_group.csv")
    write_csv(make_qc_attrition_summary(qc, ["sex"]), "results/tables/phase4a_ds007823_technical_attrition_by_sex.csv")
    write_csv(make_qc_attrition_summary(qc, ["group_original", "sex"]), "results/tables/phase4a_ds007823_technical_attrition_by_group_sex.csv")
    provenance = make_provenance_record(
        "scripts/21_run_ds007823_qc_review.py",
        [CONFIG_PATH],
        {
            "raw_manifest_rows": len(manifest),
            "raw_reading_rows": len(raw),
            "qc_rows": len(qc),
            "subject_condition_ready_rows": int((subject_readiness["readiness_status"] == "ready_for_later_modeling_review").sum()),
            "raw_files_touched": False,
        },
    )
    write_provenance_json(provenance, resolve_project_path("results/logs/phase4a_qc_review_provenance.json"))
    print(f"QC review complete: rows={len(qc)}, ready_rows={(subject_readiness['readiness_status'] == 'ready_for_later_modeling_review').sum()}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

