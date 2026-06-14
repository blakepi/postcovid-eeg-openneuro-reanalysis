# ruff: noqa: E501

import pandas as pd

from postcovid_eeg.one_shot_models import (
    add_standardized_qc_covariates,
    design_diagnostics,
    final_model_recommendation,
)


def _dataset() -> pd.DataFrame:
    rows = []
    for group in ["control", "covid"]:
        for i in range(4):
            rows.append({"subject_id": f"{group}-{i}", "condition": "eyes_closed", "group_harmonized": group, "sex": "F" if i % 2 else "M", "effective_clean_data_seconds": 100 + i, "rejected_epoch_fraction": 0.1 * i, "bad_channel_fraction": 0.01 * i})
    return pd.DataFrame(rows)


def test_final_model_selection_does_not_use_significance() -> None:
    data = add_standardized_qc_covariates(_dataset())
    design = design_diagnostics(data)
    rec = final_model_recommendation(design, pd.DataFrame())

    assert "p-value" in rec.loc[0, "selection_basis"]
    assert rec.loc[0, "selected_primary_model"] == "group_plus_sex_primary"
