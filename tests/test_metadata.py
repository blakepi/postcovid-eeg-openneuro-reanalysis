import pandas as pd
import pytest

from postcovid_eeg.metadata import (
    MetadataError,
    basic_range_checks,
    summarize_categorical_values,
    summarize_missingness,
    validate_columns,
)


def test_validate_columns_raises_on_missing_required_column() -> None:
    frame = pd.DataFrame({"participant_id": ["sub-01"]})

    with pytest.raises(MetadataError, match="age"):
        validate_columns(frame, ("participant_id", "age"), context="participants")


def test_summarize_missingness_counts_missing_values() -> None:
    frame = pd.DataFrame({"participant_id": ["sub-01", "sub-02"], "age": [30, None]})

    summary = summarize_missingness(frame)

    row = summary.loc[summary["column"] == "age"].iloc[0]
    assert row["n_missing"] == 1
    assert row["pct_missing"] == 50.0


def test_summarize_categorical_values_lists_low_cardinality_values() -> None:
    frame = pd.DataFrame({"sex": ["F", "M", "F"], "age": [20, 21, 22]})

    summary = summarize_categorical_values(frame)

    assert "F; M" in summary.loc[summary["column"] == "sex", "values"].iloc[0]


def test_basic_range_checks_identifies_impossible_age() -> None:
    frame = pd.DataFrame({"age": [22, 140, -1]})

    checks = basic_range_checks(frame)

    assert checks.loc[checks["column"] == "age", "n_invalid"].iloc[0] == 2
