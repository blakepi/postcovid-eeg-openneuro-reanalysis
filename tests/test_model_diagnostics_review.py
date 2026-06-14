# ruff: noqa: E501

import pandas as pd

from postcovid_eeg.model_diagnostics_review import flag_diagnostic_issues


def _config() -> dict:
    return {"diagnostic_flags": {"high_condition_number_threshold": 1000, "high_standardized_residual_threshold": 3, "high_cooks_distance_threshold": 1, "min_condition_subjects_primary": 100, "min_condition_subjects_secondary": 40, "min_group_subjects_primary": 40, "min_group_subjects_secondary": 15}}


def test_diagnostic_flags_classify_major_rows() -> None:
    diagnostics = pd.DataFrame({"condition": ["eyes_closed"], "condition_role": ["primary"], "model_tier": ["m"], "n_total": [148], "n_control": [72], "n_covid": [76], "condition_number": [1200], "max_abs_standardized_residual": [3.5], "max_cooks_distance": [1.2], "nobs": [148], "warnings": [""]})
    flagged = flag_diagnostic_issues(diagnostics, _config())

    assert flagged.loc[0, "flag_high_condition_number"]
    assert flagged.loc[0, "diagnostic_status"] == "do_not_interpret_without_review"
