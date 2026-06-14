# ruff: noqa: E501

import pandas as pd

from postcovid_eeg.phase5b_sensitivity import run_phase5b_sensitivity


def _config() -> dict:
    return {"sensitivity_rules": {"influence_exclusion": {"enabled": True}, "min_effective_clean_seconds": {"enabled": True, "thresholds_sec": [30]}}}


def test_missing_sensitivity_dataset_yields_partial_status() -> None:
    results = pd.DataFrame({"condition": ["eyes_open"], "condition_role": ["secondary_exploratory"], "feature_family": ["f"], "feature_name": ["x"], "region": ["r"], "model_tier": ["model_1_unadjusted_group"], "coef": [1.0], "p_value": [0.04], "q_value": [0.8], "model_status": ["completed"]})
    sensitivity, feasibility = run_phase5b_sensitivity(results, pd.DataFrame(), _config(), {"models": {"tiers": {}}})

    assert "not_runnable_missing_model_dataset" in sensitivity["status"].tolist()
    assert "not_runnable_missing_model_dataset" in feasibility["status"].tolist()
