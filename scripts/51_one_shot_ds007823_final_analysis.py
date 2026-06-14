"""Run ds007823 reduced-model review and final synthesis."""

# ruff: noqa: E501,I001

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import resolve_project_path  # noqa: E402
from postcovid_eeg.one_shot_models import add_standardized_qc_covariates, apply_fdr, design_diagnostics, final_model_recommendation, run_reduced_models, summarize_final_results  # noqa: E402
from postcovid_eeg.one_shot_reporting import markdown_table, write_csv, write_markdown  # noqa: E402


def main() -> int:
    dataset = pd.read_csv(resolve_project_path("results/tables/phase5a_ds007823_analysis_dataset_long.csv"))
    dataset = add_standardized_qc_covariates(dataset)
    design = design_diagnostics(dataset)
    results, diagnostics = run_reduced_models(dataset)
    fdr = apply_fdr(results)
    recommendation = final_model_recommendation(design, diagnostics)
    summaries = summarize_final_results(fdr)
    phase5a = pd.read_csv(resolve_project_path("results/tables/phase5a_ds007823_fdr_results.csv"))
    phase5b = pd.read_csv(resolve_project_path("results/tables/phase5b_ds007823_robustness_classification.csv"))
    comparison = pd.DataFrame(
        [
            {"source": "phase5a_all_tiers", "models": len(phase5a), "nominal_p_lt_0_05": int(phase5a["p_value"].lt(0.05).sum()), "fdr_q_lt_0_05": int(phase5a["q_value"].lt(0.05).sum()), "notes": "Original first-pass model universe."},
            {"source": "phase5b_review", "models": len(phase5b), "nominal_p_lt_0_05": int(phase5b["p_value"].lt(0.05).sum()), "fdr_q_lt_0_05": int(phase5b["q_value"].lt(0.05).sum()), "notes": "Reviewed outputs with diagnostic flags."},
            {"source": "one_shot_group_plus_sex_primary", "models": len(fdr[fdr["model_tier"].eq("group_plus_sex_primary")]), "nominal_p_lt_0_05": int(fdr[fdr["model_tier"].eq("group_plus_sex_primary")]["p_value"].lt(0.05).sum()), "fdr_q_lt_0_05": int(fdr[fdr["model_tier"].eq("group_plus_sex_primary")]["q_value"].lt(0.05).sum()), "notes": "Final reduced primary model plan."},
        ]
    )
    qc = pd.read_csv(resolve_project_path("results/tables/phase3b_ds007823_full_preprocessing_qc.csv"))
    qc_attrition = qc.groupby(["condition", "qc_status"], dropna=False).size().reset_index(name="subject_condition_rows")
    for frame, path in [
        (design, "results/tables/one_shot_ds007823_design_diagnostics.csv"),
        (results, "results/tables/one_shot_ds007823_reduced_model_results.csv"),
        (diagnostics, "results/tables/one_shot_ds007823_reduced_model_diagnostics.csv"),
        (fdr, "results/tables/one_shot_ds007823_reduced_model_fdr_results.csv"),
        (comparison, "results/tables/one_shot_ds007823_model_plan_comparison.csv"),
        (recommendation, "results/tables/one_shot_ds007823_final_model_recommendation.csv"),
        (summaries["summary"], "results/tables/one_shot_ds007823_final_results_summary.csv"),
        (summaries["primary"], "results/tables/one_shot_ds007823_primary_eyes_closed_summary.csv"),
        (summaries["secondary"], "results/tables/one_shot_ds007823_secondary_eyes_open_summary.csv"),
        (summaries["family"], "results/tables/one_shot_ds007823_feature_family_summary.csv"),
        (qc_attrition, "results/tables/one_shot_ds007823_qc_attrition_summary.csv"),
    ]:
        write_csv(frame, resolve_project_path(path))
    ec = summaries["summary"][summaries["summary"]["condition"].eq("eyes_closed")]
    eo = summaries["summary"][summaries["summary"]["condition"].eq("eyes_open")]
    ec_nom = int(ec["nominal_p_lt_0_05"].sum()) if not ec.empty else 0
    ec_fdr = int(ec["fdr_q_lt_0_05"].sum()) if not ec.empty else 0
    eo_nom = int(eo["nominal_p_lt_0_05"].sum()) if not eo.empty else 0
    eo_fdr = int(eo["fdr_q_lt_0_05"].sum()) if not eo.empty else 0
    interpretation = [
        "## Final model plan",
        markdown_table(recommendation),
        "## Final reduced-model summary",
        markdown_table(summaries["summary"]),
        "## Cautious interpretation",
        f"The final group-plus-sex model yielded {ec_nom} nominal and {ec_fdr} FDR-corrected primary eyes-closed rows. This supports a cautious FDR-negative interpretation for the tested ds007823 primary feature set, not a claim that post-COVID status has no EEG correlates.",
        f"The secondary eyes-open model yielded {eo_nom} nominal and {eo_fdr} FDR-corrected rows. Eyes-open remains exploratory; nominal-only rows are hypothesis-generating review flags only.",
        "The simultaneous QC-adjusted Phase 5A tier is not used as the primary model because Phase 5B identified diagnostic instability. Single-QC terms are retained as sensitivity checks.",
    ]
    write_markdown(resolve_project_path("docs/one_shot_ds007823_results_interpretation.md"), "One-Shot ds007823 Results Interpretation", interpretation)
    print("One-shot ds007823 final analysis complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
