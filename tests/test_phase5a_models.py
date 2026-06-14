# ruff: noqa: E501

import pandas as pd

from postcovid_eeg.phase5a_models import (
    apply_fdr_correction,
    audit_planned_models,
    fit_approved_ols_hc3_models,
)


def _config() -> dict:
    return {"models": {"minimum_n_per_group": {"eyes_closed": 3}, "minimum_total_n": {"eyes_closed": 6}, "tiers": {"model_1_unadjusted_group": {"covariates": []}, "model_2_sex_adjusted": {"covariates": ["sex"]}, "model_3_qc_adjusted": {"covariates": ["sex", "effective_clean_data_seconds", "rejected_epoch_fraction", "bad_channel_fraction"]}}}}


def _dataset(n_per_group: int = 4) -> pd.DataFrame:
    rows = []
    for group in ["control", "covid"]:
        for i in range(n_per_group):
            rows.append({"dataset": "ds007823", "subject_id": f"{group}-{i}", "condition": "eyes_closed", "condition_role": "primary", "feature_scope": "theta", "feature_role": "primary", "feature_family": "relative_bandpower", "feature_name": "relative_theta_power", "region": "frontal", "group_harmonized": group, "sex": "F" if i % 2 == 0 else "M", "effective_clean_data_seconds": 100 + i, "rejected_epoch_fraction": 0.05 * i, "bad_channel_fraction": 0.01 * i, "feature_value": float(i) + (1.0 if group == "covid" else 0.0)})
    return pd.DataFrame(rows)


def test_design_audit_skips_insufficient_group_counts() -> None:
    audit, plan, skips = audit_planned_models(_dataset(2), _config())

    assert not audit.empty
    assert set(plan["model_status"]) == {"skipped"}
    assert skips["skip_reason"].str.contains("below minimum").all()


def test_models_fit_and_fdr_correction_runs() -> None:
    audit, plan, _ = audit_planned_models(_dataset(4), _config())
    results, diagnostics = fit_approved_ols_hc3_models(_dataset(4), _config(), plan)
    corrected = apply_fdr_correction(results)

    assert "planned" in set(audit["model_status"])
    assert "completed" in set(results["model_status"])
    assert "q_value" in corrected.columns
    assert not diagnostics.empty


def test_rank_deficient_or_near_zero_predictor_tier_is_skipped() -> None:
    frame = _dataset(4)
    frame["bad_channel_fraction"] = 0.0
    _, plan, skips = audit_planned_models(frame, _config())

    assert "model_3_qc_adjusted" in skips["model_tier"].tolist()
    assert plan[plan["model_tier"].eq("model_3_qc_adjusted")]["model_status"].eq("skipped").all()
