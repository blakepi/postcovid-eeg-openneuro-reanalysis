"""Summarize Phase 5A sensitivity and robustness patterns."""

# ruff: noqa: E501,I001

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_semantics import load_ds007823_semantic_lock  # noqa: E402
from postcovid_eeg.modeling_lock import load_modeling_lock, validate_modeling_lock_for_phase5a  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402

CONFIG_PATH = "config/ds007823_phase5a_inference.yaml"


def _write_csv(frame: pd.DataFrame, path: str) -> None:
    output = resolve_project_path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)


def _direction(value: float) -> str:
    if pd.isna(value):
        return "missing"
    if value > 0:
        return "positive"
    if value < 0:
        return "negative"
    return "zero"


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    semantic = load_ds007823_semantic_lock(config["inputs"]["semantic_lock"])
    modeling_lock = load_modeling_lock(config["inputs"]["modeling_lock"])
    validate_modeling_lock_for_phase5a(modeling_lock, semantic)
    results = pd.read_csv(resolve_project_path(config["outputs"]["fdr_results"]))
    diagnostics = pd.read_csv(resolve_project_path(config["outputs"]["model_diagnostics"]))
    completed = results[results["model_status"].eq("completed")].copy()
    if completed.empty:
        sensitivity = pd.DataFrame(columns=["condition", "model_tier", "completed_models", "nominal_p_lt_0_05", "fdr_q_lt_0_05", "median_abs_hedges_g", "notes"])
    else:
        sensitivity = (
            completed.assign(nominal=completed["p_value"].lt(0.05), fdr=completed["q_value"].lt(0.05), abs_g=completed["hedges_g"].abs())
            .groupby(["condition", "condition_role", "model_tier"], dropna=False)
            .agg(completed_models=("model_status", "size"), nominal_p_lt_0_05=("nominal", "sum"), fdr_q_lt_0_05=("fdr", "sum"), median_abs_hedges_g=("abs_g", "median"))
            .reset_index()
        )
        sensitivity["notes"] = "Counts are statistical output summaries only; not mechanistic interpretation."
    key_cols = ["feature_family", "feature_name", "region", "model_tier"]
    pivot = completed.pivot_table(index=key_cols, columns="condition", values="coef", aggfunc="first").reset_index() if not completed.empty else pd.DataFrame()
    if pivot.empty or "eyes_closed" not in pivot.columns or "eyes_open" not in pivot.columns:
        condition_summary = pd.DataFrame(columns=[*key_cols, "eyes_closed_direction", "eyes_open_direction", "direction_consistent", "notes"])
    else:
        condition_summary = pivot.copy()
        condition_summary["eyes_closed_direction"] = condition_summary["eyes_closed"].map(_direction)
        condition_summary["eyes_open_direction"] = condition_summary["eyes_open"].map(_direction)
        condition_summary["direction_consistent"] = condition_summary["eyes_closed_direction"].eq(condition_summary["eyes_open_direction"])
        condition_summary["notes"] = "Eyes-open is secondary/exploratory; consistency is not replication."
    unadjusted = completed[completed["model_tier"].eq("model_1_unadjusted_group")]
    qc = completed[completed["model_tier"].eq("model_3_qc_adjusted")]
    if unadjusted.empty or qc.empty:
        qc_impact = pd.DataFrame(columns=[*key_cols[:-1], "coef_unadjusted", "coef_qc_adjusted", "coef_delta_qc_minus_unadjusted", "notes"])
    else:
        merged = unadjusted.merge(qc, on=["condition", "feature_family", "feature_name", "region"], suffixes=("_unadjusted", "_qc_adjusted"))
        qc_impact = merged[
            [
                "condition",
                "feature_family",
                "feature_name",
                "region",
                "coef_unadjusted",
                "coef_qc_adjusted",
                "p_value_unadjusted",
                "p_value_qc_adjusted",
                "q_value_unadjusted",
                "q_value_qc_adjusted",
            ]
        ].copy()
        qc_impact["coef_delta_qc_minus_unadjusted"] = qc_impact["coef_qc_adjusted"] - qc_impact["coef_unadjusted"]
        qc_impact["abs_delta"] = np.abs(qc_impact["coef_delta_qc_minus_unadjusted"])
        qc_impact["notes"] = "QC covariate impact summary; inspect diagnostics before interpretation."
    flagged = diagnostics.copy()
    if not flagged.empty:
        flagged["diagnostic_flag"] = flagged.get("condition_number", pd.Series(dtype=float)).gt(1000) | flagged.get("max_abs_standardized_residual", pd.Series(dtype=float)).gt(3) | flagged.get("max_cooks_distance", pd.Series(dtype=float)).gt(1)
        diagnostic_counts = flagged.groupby(["condition", "model_tier"], dropna=False)["diagnostic_flag"].sum().reset_index(name="diagnostic_flag_count")
        sensitivity = sensitivity.merge(diagnostic_counts, on=["condition", "model_tier"], how="left") if not sensitivity.empty else sensitivity
    _write_csv(sensitivity, config["outputs"]["sensitivity_summary"])
    _write_csv(condition_summary, config["outputs"]["condition_comparison_summary"])
    _write_csv(qc_impact, config["outputs"]["qc_covariate_impact"])
    provenance = make_provenance_record("scripts/34_summarize_phase5a_sensitivity.py", [CONFIG_PATH, config["outputs"]["fdr_results"], config["outputs"]["model_diagnostics"]], {"sensitivity_rows": len(sensitivity), "condition_comparison_rows": len(condition_summary), "qc_impact_rows": len(qc_impact)})
    write_provenance_json(provenance, resolve_project_path("results/logs/phase5a_sensitivity_provenance.json"))
    print(f"Phase 5A sensitivity summaries complete: rows={len(sensitivity)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
