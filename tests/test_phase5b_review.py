# ruff: noqa: E501

import pandas as pd
import pytest

from postcovid_eeg.phase5b_review import Phase5BValidationError, validate_phase5a_outputs


def _results(**updates) -> pd.DataFrame:
    row = {
        "dataset": "ds007823",
        "condition": "eyes_closed",
        "condition_role": "primary",
        "feature_family": "relative_bandpower",
        "feature_name": "relative_theta_power",
        "region": "frontal",
        "model_tier": "model_1_unadjusted_group",
        "outcome": "feature_value",
        "predictor": "group_harmonized",
        "contrast": "covid_vs_control",
        "n_total": 10,
        "n_control": 5,
        "n_covid": 5,
        "coef": 0.1,
        "std_error": 0.1,
        "ci_low": -0.1,
        "ci_high": 0.3,
        "p_value": 0.2,
        "fdr_scope": "scope",
        "q_value": 0.8,
        "hedges_g": 0.1,
        "hedges_g_ci_low": -0.2,
        "hedges_g_ci_high": 0.4,
        "model_status": "completed",
        "skip_reason": "",
        "warnings": "",
    }
    row.update(updates)
    return pd.DataFrame([row])


def test_phase5a_output_validation_accepts_safe_rows() -> None:
    safe = pd.concat([_results(), _results(condition="eyes_open", condition_role="secondary_exploratory")], ignore_index=True)
    validation = validate_phase5a_outputs(safe, pd.DataFrame({"x": [1]}), pd.DataFrame())

    assert validation["status"].isin(["pass", "warn"]).all()


def test_phase5a_output_validation_catches_forbidden_rows() -> None:
    with pytest.raises(Phase5BValidationError):
        validate_phase5a_outputs(_results(dataset="ds007605", condition="recovery", feature_name="aperiodic_proxy"), pd.DataFrame({"x": [1]}), pd.DataFrame())
