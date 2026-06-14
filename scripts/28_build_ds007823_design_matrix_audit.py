"""Build predictor-only ds007823 design matrix audits for Phase 4B."""

# ruff: noqa: E501,I001,F401

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.design_matrix_audit import (  # noqa: E402
    check_covariate_missingness,
    check_predictor_balance_counts,
    write_design_matrix_audit,
)
from postcovid_eeg.modeling_reporting import NO_INFERENCE_SENTENCE, markdown_table  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402

CONFIG_PATH = "config/ds007823_statistical_analysis_plan.yaml"


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    candidate = pd.read_csv(resolve_project_path("results/tables/phase4b_ds007823_model_candidate_features_long.csv"))
    subject_condition = candidate.drop_duplicates(["subject_id", "condition"]).copy()
    covariates = ["group_harmonized", "sex", "age", "effective_clean_data_seconds", "rejected_epoch_fraction", "bad_channel_fraction", "n_eeg_channels"]
    availability = check_covariate_missingness(subject_condition, covariates)
    design = write_design_matrix_audit(
        subject_condition,
        config["model_tiers"],
        "results/tables/phase4b_ds007823_design_matrix_audit.csv",
    )
    balance = check_predictor_balance_counts(subject_condition)
    availability.to_csv(resolve_project_path("results/tables/phase4b_ds007823_covariate_availability.csv"), index=False)
    balance.to_csv(resolve_project_path("results/tables/phase4b_ds007823_predictor_balance_counts.csv"), index=False)
    report = resolve_project_path("results/reports/phase4b_ds007823_design_matrix_audit_report.md")
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(
        "# Phase 4B ds007823 Design Matrix Audit Report\n\n"
        + NO_INFERENCE_SENTENCE
        + "\n\nPredictor-only design matrices were audited without feature outcomes, model coefficients, p-values, confidence intervals, or effect sizes.\n\n"
        + "## Design matrix rank\n\n"
        + markdown_table(design, 40)
        + "\n\n## Covariate availability\n\n"
        + markdown_table(availability, 40)
        + "\n",
        encoding="utf-8",
    )
    provenance = make_provenance_record(
        "scripts/28_build_ds007823_design_matrix_audit.py",
        [CONFIG_PATH, "results/tables/phase4b_ds007823_model_candidate_features_long.csv"],
        {"design_rows": len(design), "covariate_rows": len(availability), "outcome_models_fit": False},
    )
    write_provenance_json(provenance, resolve_project_path("results/logs/phase4b_design_matrix_audit_provenance.json"))
    print(f"Phase 4B predictor-only design audit complete: design_rows={len(design)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
