"""Phase 5B robustness and interpretation-readiness classification."""

# ruff: noqa: E501

from __future__ import annotations

import pandas as pd


def classify_robustness(row: pd.Series) -> str:
    """Classify one reviewed model result conservatively."""

    if row.get("model_status") != "completed":
        return "not_reviewable_missing_inputs"
    if row.get("diagnostic_status") in {"do_not_interpret_without_review", "major_flags"}:
        return "unstable_due_to_diagnostics"
    if bool(row.get("flag_high_cooks_distance", False)):
        return "unstable_due_to_influence"
    if bool(row.get("p_value", 1.0) < 0.05) and not bool(row.get("q_value", 1.0) < 0.05):
        return "nominal_only_not_fdr"
    if not bool(row.get("q_value", 1.0) < 0.05):
        return "no_signal_fdr_negative"
    return "robust_direction_but_not_significant"


def classify_interpretation_readiness(row: pd.Series) -> str:
    """Classify whether a row is ready for interpretation review."""

    robustness = str(row.get("robustness_class", ""))
    condition = str(row.get("condition", ""))
    if robustness in {"unstable_due_to_diagnostics", "unstable_due_to_influence"}:
        return "requires_sensitivity_rerun"
    if robustness == "nominal_only_not_fdr":
        return "ready_for_descriptive_only" if condition == "eyes_open" else "requires_sensitivity_rerun"
    if robustness == "no_signal_fdr_negative" and condition == "eyes_closed":
        return "ready_for_cautious_negative_result_interpretation"
    if robustness == "no_signal_fdr_negative":
        return "ready_for_descriptive_only"
    if robustness == "not_reviewable_missing_inputs":
        return "do_not_interpret"
    return "requires_model_redesign"


def classify_phase5b_results(review_table: pd.DataFrame, sensitivity: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Assign robustness and interpretation-readiness classes."""

    classified = review_table.copy()
    classified["robustness_class"] = classified.apply(classify_robustness, axis=1)
    classified["interpretation_readiness_class"] = classified.apply(classify_interpretation_readiness, axis=1)
    classified["phase5b_note"] = classified.apply(
        lambda row: "Nominal-only result is not FDR-supported and remains a review flag only." if row["robustness_class"] == "nominal_only_not_fdr" else "Review classification is based on diagnostics, FDR status, and condition role.",
        axis=1,
    )
    readiness = (
        classified.groupby(["condition", "condition_role", "model_tier", "robustness_class", "interpretation_readiness_class"], dropna=False)
        .size()
        .reset_index(name="models")
    )
    if not sensitivity.empty:
        sens_summary = sensitivity.groupby(["sensitivity_check", "status"], dropna=False).size().reset_index(name="sensitivity_rows")
        readiness["sensitivity_summary_note"] = "; ".join(f"{row.sensitivity_check}:{row.status}={row.sensitivity_rows}" for row in sens_summary.itertuples())
    return classified, readiness
