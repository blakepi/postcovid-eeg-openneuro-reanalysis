# ruff: noqa: E501

import pandas as pd

from postcovid_eeg.design_matrix_audit import (
    build_predictor_design_matrix,
    check_covariate_missingness,
    check_design_matrix_rank,
)


def test_predictor_only_matrix_construction_and_rank() -> None:
    frame = pd.DataFrame(
        {
            "group_harmonized": ["control", "covid", "control", "covid"],
            "sex": ["F", "F", "M", "M"],
            "effective_clean_data_seconds": [100, 120, 140, 160],
        }
    )
    design, used = build_predictor_design_matrix(
        frame,
        ["group_harmonized", "sex", "effective_clean_data_seconds"],
    )
    rank = check_design_matrix_rank(design)

    assert used == ["group_harmonized", "sex", "effective_clean_data_seconds"]
    assert "intercept" in design.columns
    assert rank["n_rows"] == 4
    assert "feature_value" not in design.columns


def test_missing_covariate_handling_and_absent_age_documented() -> None:
    frame = pd.DataFrame({"group_harmonized": ["control"], "sex": ["F"]})
    missingness = check_covariate_missingness(frame, ["group_harmonized", "age"])

    age = missingness[missingness["covariate"] == "age"].iloc[0]
    assert not bool(age["present"])
    assert "age unavailable" in age["notes"]
