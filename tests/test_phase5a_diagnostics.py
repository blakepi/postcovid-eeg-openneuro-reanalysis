# ruff: noqa: E501

import pandas as pd

from postcovid_eeg.phase5a_diagnostics import (
    check_model_assumptions_summary,
    flag_influential_observations,
    summarize_residuals,
)


def test_phase5a_diagnostics_helpers_return_tables() -> None:
    diagnostics = pd.DataFrame({"model_status": ["completed"], "condition": ["eyes_closed"], "model_tier": ["model_1_unadjusted_group"], "condition_number": [10.0], "r_squared": [0.1], "max_abs_standardized_residual": [2.0], "max_cooks_distance": [0.2]})

    assert not check_model_assumptions_summary(diagnostics).empty
    assert not flag_influential_observations(diagnostics).empty
    assert "condition_number" in summarize_residuals(diagnostics).columns
