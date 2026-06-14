"""Run Phase 4A ds007823 feature-readiness review."""

# ruff: noqa: E501,E712,I001,F401

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.feature_readiness import (  # noqa: E402
    audit_feature_duplicates,
    audit_feature_inventory,
    audit_feature_missingness,
    audit_feature_schema,
    audit_feature_status,
    identify_feature_family_coverage,
    make_analytic_readiness_table,
    make_feature_readiness_table,
    validate_feature_table_schema,
    write_csv,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402

CONFIG_PATH = "config/ds007823_qc_review.yaml"


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    feature_table = pd.read_csv(resolve_project_path(config["inputs"]["feature_table"]))
    subject_readiness = pd.read_csv(resolve_project_path("results/tables/phase4a_ds007823_subject_condition_readiness.csv"))
    validate_feature_table_schema(feature_table)
    schema = audit_feature_schema(feature_table)
    inventory = audit_feature_inventory(feature_table)
    duplicates = audit_feature_duplicates(feature_table)
    missingness = audit_feature_missingness(feature_table)
    status = audit_feature_status(feature_table)
    readiness = make_feature_readiness_table(feature_table)
    analytic = make_analytic_readiness_table(feature_table, subject_readiness)
    coverage = identify_feature_family_coverage(feature_table)
    write_csv(schema, "results/tables/phase4a_ds007823_feature_schema_audit.csv")
    write_csv(inventory, "results/tables/phase4a_ds007823_feature_inventory.csv")
    write_csv(duplicates, "results/tables/phase4a_ds007823_feature_duplicates.csv")
    write_csv(missingness, "results/tables/phase4a_ds007823_feature_missingness.csv")
    write_csv(status, "results/tables/phase4a_ds007823_feature_status_summary.csv")
    write_csv(readiness, "results/tables/phase4a_ds007823_feature_readiness.csv")
    write_csv(analytic, "results/tables/phase4a_ds007823_analytic_readiness_table.csv")
    write_csv(coverage, "results/tables/phase4a_ds007823_feature_family_coverage.csv")
    provenance = make_provenance_record(
        "scripts/22_run_ds007823_feature_readiness_review.py",
        [CONFIG_PATH, config["inputs"]["feature_table"]],
        {
            "feature_rows": len(feature_table),
            "duplicate_rows": len(duplicates),
            "analytic_rows": len(analytic),
            "allowed_for_inference_now_all_false": bool((analytic["allowed_for_inference_now"] == False).all()),
            "raw_files_touched": False,
        },
    )
    write_provenance_json(provenance, resolve_project_path("results/logs/phase4a_feature_readiness_provenance.json"))
    print(f"Feature readiness complete: feature_rows={len(feature_table)}, analytic_rows={len(analytic)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

