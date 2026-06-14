"""Phase 5B sensitivity and robustness checks."""

# ruff: noqa: E501

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from postcovid_eeg.phase5a_models import apply_fdr_correction, fit_approved_ols_hc3_models


def _direction(value: float) -> str:
    if pd.isna(value):
        return "missing"
    if value > 0:
        return "positive"
    if value < 0:
        return "negative"
    return "zero"


def compare_model_tiers(results: pd.DataFrame) -> pd.DataFrame:
    """Compare directions and FDR/nominal status across pre-existing Phase 5A tiers."""

    key = ["condition", "condition_role", "feature_family", "feature_name", "region"]
    pairs = [
        ("model_1_unadjusted_group", "model_2_sex_adjusted", "sex_adjusted_vs_unadjusted"),
        ("model_1_unadjusted_group", "model_3_qc_adjusted", "qc_adjusted_vs_unadjusted"),
    ]
    rows: list[dict[str, Any]] = []
    for left, right, label in pairs:
        lframe = results[results["model_tier"].eq(left)]
        rframe = results[results["model_tier"].eq(right)]
        merged = lframe.merge(rframe, on=key, suffixes=("_left", "_right"))
        for _, row in merged.iterrows():
            rows.append(
                {
                    "sensitivity_check": label,
                    "dataset": "ds007823",
                    "condition": row["condition"],
                    "condition_role": row["condition_role"],
                    "feature_family": row["feature_family"],
                    "feature_name": row["feature_name"],
                    "region": row["region"],
                    "model_tier": f"{left}__vs__{right}",
                    "status": "completed",
                    "primary_coef": row["coef_left"],
                    "sensitivity_coef": row["coef_right"],
                    "primary_p_value": row["p_value_left"],
                    "sensitivity_p_value": row["p_value_right"],
                    "primary_q_value": row["q_value_left"],
                    "sensitivity_q_value": row["q_value_right"],
                    "direction_concordant": _direction(row["coef_left"]) == _direction(row["coef_right"]),
                    "nominal_concordant": bool(row["p_value_left"] < 0.05) == bool(row["p_value_right"] < 0.05),
                    "fdr_concordant": bool(row["q_value_left"] < 0.05) == bool(row["q_value_right"] < 0.05),
                    "excluded_observations": 0,
                    "notes": "Tier concordance review only; do not select tiers based on significance.",
                }
            )
    return pd.DataFrame(rows)


def run_clean_time_sensitivity(dataset: pd.DataFrame, phase5a_config: dict[str, Any], thresholds: list[int]) -> pd.DataFrame:
    """Rerun approved model universe after pre-specified clean-time thresholds."""

    rows: list[pd.DataFrame] = []
    for threshold in thresholds:
        subset = dataset[pd.to_numeric(dataset["effective_clean_data_seconds"], errors="coerce").ge(threshold)].copy()
        if subset.empty:
            rows.append(pd.DataFrame([{"sensitivity_check": "min_effective_clean_seconds", "threshold_sec": threshold, "status": "not_runnable_empty_dataset", "notes": "No rows met threshold."}]))
            continue
        results, _ = fit_approved_ols_hc3_models(subset, phase5a_config)
        corrected = apply_fdr_correction(results)
        corrected["sensitivity_check"] = "min_effective_clean_seconds"
        corrected["threshold_sec"] = threshold
        corrected["status"] = corrected["model_status"]
        corrected["sensitivity_coef"] = corrected["coef"]
        corrected["sensitivity_p_value"] = corrected["p_value"]
        corrected["sensitivity_q_value"] = corrected["q_value"]
        corrected["excluded_observations"] = int(dataset["subject_id"].nunique() - subset["subject_id"].nunique())
        corrected["notes"] = "Pre-specified clean-time sensitivity; not used to replace primary Phase 5A results."
        rows.append(corrected)
    return pd.concat(rows, ignore_index=True, sort=False) if rows else pd.DataFrame()


def _filter_model_frame(dataset: pd.DataFrame, row: pd.Series) -> pd.DataFrame:
    mask = pd.Series(True, index=dataset.index)
    for column in ["condition", "feature_family", "feature_name", "region"]:
        mask &= dataset[column].astype(str).eq(str(row[column]))
    return dataset[mask].copy()


def run_influence_sensitivity(dataset: pd.DataFrame, results: pd.DataFrame) -> pd.DataFrame:
    """Rerun each Phase 5A model after excluding observations with Cook's distance > 4/n."""

    rows: list[dict[str, Any]] = []
    completed = results[results["model_status"].eq("completed")].copy()
    for _, row in completed.iterrows():
        frame = _filter_model_frame(dataset, row)
        formula = str(row["formula"])
        base = {
            "sensitivity_check": "influence_exclusion_cooks_gt_4_over_n",
            "dataset": "ds007823",
            "condition": row["condition"],
            "condition_role": row["condition_role"],
            "feature_family": row["feature_family"],
            "feature_name": row["feature_name"],
            "region": row["region"],
            "model_tier": row["model_tier"],
            "primary_coef": row["coef"],
            "primary_p_value": row["p_value"],
            "primary_q_value": row["q_value"],
            "threshold_rule": "4/n",
        }
        try:
            model = smf.ols(formula=formula, data=frame).fit(cov_type="HC3")
            cooks = pd.Series(model.get_influence().cooks_distance[0], index=frame.index)
            threshold = 4 / float(model.nobs)
            keep = cooks.le(threshold)
            excluded = int((~keep).sum())
            if excluded == 0:
                rows.append({**base, "status": "completed_no_high_cook_observations", "sensitivity_coef": row["coef"], "sensitivity_p_value": row["p_value"], "sensitivity_q_value": np.nan, "direction_concordant": True, "excluded_observations": 0, "notes": "No observations exceeded Cook's distance > 4/n."})
                continue
            sensitivity_frame = frame.loc[keep].copy()
            if sensitivity_frame["group_harmonized"].nunique() < 2 or sensitivity_frame.groupby("group_harmonized")["subject_id"].nunique().min() < 3:
                rows.append({**base, "status": "not_runnable_after_exclusion", "sensitivity_coef": np.nan, "sensitivity_p_value": np.nan, "sensitivity_q_value": np.nan, "direction_concordant": False, "excluded_observations": excluded, "notes": "Influence exclusion left insufficient group counts."})
                continue
            rerun = smf.ols(formula=formula, data=sensitivity_frame).fit(cov_type="HC3")
            term = [name for name in rerun.params.index if "group_harmonized" in name and "covid" in name][0]
            rows.append({**base, "status": "completed", "sensitivity_coef": float(rerun.params[term]), "sensitivity_p_value": float(rerun.pvalues[term]), "sensitivity_q_value": np.nan, "direction_concordant": _direction(row["coef"]) == _direction(float(rerun.params[term])), "excluded_observations": excluded, "notes": "Sensitivity rerun after excluding observations with Cook's distance > 4/n; not a replacement primary model."})
        except Exception as exc:  # noqa: BLE001
            rows.append({**base, "status": "not_runnable_model_error", "sensitivity_coef": np.nan, "sensitivity_p_value": np.nan, "sensitivity_q_value": np.nan, "direction_concordant": False, "excluded_observations": np.nan, "notes": str(exc)})
    return pd.DataFrame(rows)


def sensitivity_feasibility_table(dataset: pd.DataFrame, config: dict[str, Any]) -> pd.DataFrame:
    """Describe which requested sensitivity checks are runnable."""

    has_dataset = dataset is not None and not dataset.empty
    return pd.DataFrame(
        [
            {"sensitivity_check": "tier_concordance", "status": "runnable", "required_input": "phase5a fdr results", "notes": "Uses saved Phase 5A outputs."},
            {"sensitivity_check": "influence_exclusion_cooks_gt_4_over_n", "status": "runnable" if has_dataset else "not_runnable_missing_model_dataset", "required_input": "phase5a analysis dataset", "notes": "Uses model-level refits from saved analysis dataset."},
            {"sensitivity_check": "min_effective_clean_seconds", "status": "runnable" if has_dataset and "effective_clean_data_seconds" in dataset.columns else "not_runnable_missing_clean_time", "required_input": "effective_clean_data_seconds", "notes": f"Configured thresholds: {config['sensitivity_rules']['min_effective_clean_seconds']['thresholds_sec']}"},
            {"sensitivity_check": "eyes_closed_primary_summary", "status": "runnable", "required_input": "phase5a fdr results", "notes": "Summary only, not a rerun."},
            {"sensitivity_check": "eyes_open_exploratory_summary", "status": "runnable", "required_input": "phase5a fdr results", "notes": "Summary only, not a rerun."},
        ]
    )


def run_phase5b_sensitivity(results: pd.DataFrame, dataset: pd.DataFrame, config: dict[str, Any], phase5a_config: dict[str, Any]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Run Phase 5B sensitivity checks where possible."""

    feasibility = sensitivity_feasibility_table(dataset, config)
    outputs = [compare_model_tiers(results)]
    if not dataset.empty:
        if config["sensitivity_rules"]["influence_exclusion"]["enabled"]:
            outputs.append(run_influence_sensitivity(dataset, results))
        if config["sensitivity_rules"]["min_effective_clean_seconds"]["enabled"]:
            thresholds = [int(value) for value in config["sensitivity_rules"]["min_effective_clean_seconds"]["thresholds_sec"]]
            outputs.append(run_clean_time_sensitivity(dataset, phase5a_config, thresholds))
    else:
        outputs.append(pd.DataFrame([{"sensitivity_check": "influence_exclusion_cooks_gt_4_over_n", "status": "not_runnable_missing_model_dataset", "notes": "Phase 5A analysis dataset unavailable."}]))
        outputs.append(pd.DataFrame([{"sensitivity_check": "min_effective_clean_seconds", "status": "not_runnable_missing_model_dataset", "notes": "Phase 5A analysis dataset unavailable."}]))
    combined = pd.concat([frame for frame in outputs if frame is not None and not frame.empty], ignore_index=True, sort=False)
    return combined, feasibility
