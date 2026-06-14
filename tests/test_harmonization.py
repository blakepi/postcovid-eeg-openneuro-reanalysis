import pandas as pd

from postcovid_eeg.harmonization import (
    STANDARD_COLUMNS,
    harmonize_metadata,
    infer_candidate_columns,
    standardize_subject_id,
    validate_harmonized_metadata,
)


def test_standardize_subject_id_adds_sub_prefix() -> None:
    assert standardize_subject_id("01") == "sub-01"
    assert standardize_subject_id("sub-02") == "sub-02"


def test_infer_candidate_columns_identifies_expected_names() -> None:
    frame = pd.DataFrame(columns=["participant_id", "age_years", "sex", "fatigue_total"])

    candidates = infer_candidate_columns(frame)

    assert candidates["age"] == ["age_years"]
    assert candidates["fatigue_score"] == ["fatigue_total"]


def test_harmonize_metadata_does_not_invent_group_labels() -> None:
    participants = pd.DataFrame({"participant_id": ["01"], "age_years": [42]})

    harmonized = harmonize_metadata("ds007823", participants, {})

    assert set(STANDARD_COLUMNS) <= set(harmonized.columns)
    assert harmonized["group_harmonized"].isna().all()
    assert harmonized["subject_id"].iloc[0] == "sub-01"


def test_validate_harmonized_metadata_reports_standard_columns() -> None:
    participants = pd.DataFrame({"participant_id": ["sub-01"]})
    harmonized = harmonize_metadata("ds007605", participants, {})

    audit = validate_harmonized_metadata(harmonized)

    assert set(audit["column"]) == set(STANDARD_COLUMNS)
