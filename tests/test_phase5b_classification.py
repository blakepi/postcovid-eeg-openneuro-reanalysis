# ruff: noqa: E501

import pandas as pd

from postcovid_eeg.phase5b_classification import classify_phase5b_results


def test_nominal_only_is_not_called_positive() -> None:
    review = pd.DataFrame({"condition": ["eyes_open"], "condition_role": ["secondary_exploratory"], "model_tier": ["m"], "model_status": ["completed"], "p_value": [0.04], "q_value": [0.8], "diagnostic_status": ["diagnostically_clean"], "flag_high_cooks_distance": [False]})
    classified, readiness = classify_phase5b_results(review, pd.DataFrame())

    assert classified.loc[0, "robustness_class"] == "nominal_only_not_fdr"
    assert "positive" not in classified.loc[0, "phase5b_note"].lower()
    assert "ready_for_descriptive_only" in readiness["interpretation_readiness_class"].tolist()
