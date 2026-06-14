"""Generate manuscript figures and tables for the one-shot run."""

# ruff: noqa: E501,I001

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import resolve_project_path  # noqa: E402
from postcovid_eeg.one_shot_figures import make_manuscript_figures  # noqa: E402
from postcovid_eeg.one_shot_reporting import markdown_table, write_csv  # noqa: E402


def _write_md_table(frame: pd.DataFrame, path: str) -> None:
    output = resolve_project_path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(markdown_table(frame, 80) + "\n", encoding="utf-8")


def main() -> int:
    fdr = pd.read_csv(resolve_project_path("results/tables/one_shot_ds007823_reduced_model_fdr_results.csv"))
    family = pd.read_csv(resolve_project_path("results/tables/one_shot_ds007823_feature_family_summary.csv"))
    qc = pd.read_csv(resolve_project_path("results/tables/phase3b_ds007823_full_preprocessing_qc.csv"))
    diag = pd.read_csv(resolve_project_path("results/tables/one_shot_ds007823_reduced_model_diagnostics.csv"))
    decision = pd.read_csv(resolve_project_path("results/tables/one_shot_ds007605_rescue_decision.csv"))
    table1 = pd.DataFrame(
        [
            {"dataset": "ds007823", "role": "primary inferential dataset", "subjects_or_rows": "169 raw files; 148 eyes-closed modeled; 46 eyes-open modeled", "status": "included", "notes": "Eyes-closed primary; eyes-open exploratory."},
            {"dataset": "ds007605", "role": "secondary rescue dataset", "subjects_or_rows": "4 pilot raw files in prior pilot", "status": "deferred", "notes": decision.loc[decision["criterion"].eq("full_ds007605_analysis_ready"), "evidence"].iloc[0]},
        ]
    )
    table2 = pd.read_csv(resolve_project_path("results/tables/one_shot_ds007823_qc_attrition_summary.csv"))
    table3 = fdr[(fdr["condition"].eq("eyes_closed")) & (fdr["model_tier"].eq("group_plus_sex_primary"))].sort_values(["q_value", "p_value"])
    table4 = pd.DataFrame(
        [
            {"component": "phase5b_high_condition_number", "models": int(pd.read_csv(resolve_project_path("results/tables/phase5b_ds007823_robustness_classification.csv"))["flag_high_condition_number"].sum()), "interpretation": "Simultaneous QC-adjusted tier is sensitivity-only."},
            {"component": "one_shot_primary_model", "models": len(table3), "interpretation": "Group-plus-sex selected on diagnostics and interpretability, not significance."},
            {"component": "ds007605_rescue", "models": 0, "interpretation": "Deferred from inferential/cross-dataset use."},
        ]
    )
    table5 = fdr[(fdr["condition"].eq("eyes_open")) & (fdr["model_tier"].eq("group_plus_sex_primary"))].sort_values(["q_value", "p_value"])
    tables = [
        (table1, "results/tables/manuscript_table1_dataset_and_cohort_summary.csv", "results/tables/markdown/table1_dataset_and_cohort_summary.md"),
        (table2, "results/tables/manuscript_table2_qc_attrition.csv", "results/tables/markdown/table2_qc_attrition.md"),
        (table3, "results/tables/manuscript_table3_primary_model_results.csv", "results/tables/markdown/table3_primary_model_results.md"),
        (table4, "results/tables/manuscript_table4_sensitivity_and_diagnostics.csv", "results/tables/markdown/table4_sensitivity_and_diagnostics.md"),
        (table5, "results/tables/manuscript_table5_secondary_exploratory_results.csv", "results/tables/markdown/table5_secondary_exploratory_results.md"),
    ]
    for frame, csv_path, md_path in tables:
        write_csv(frame, resolve_project_path(csv_path))
        _write_md_table(frame, md_path)
    figure_paths = make_manuscript_figures(family, qc, fdr, diag, resolve_project_path("results/figures/manuscript"))
    captions = pd.DataFrame([{"figure": Path(path).name, "path": str(path), "caption": "Manuscript figure generated from one-shot outputs; interpret with FDR and exploratory-status guardrails."} for path in figure_paths])
    write_csv(captions, resolve_project_path("results/tables/one_shot_manuscript_figure_manifest.csv"))
    print("One-shot figures and manuscript tables generated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
