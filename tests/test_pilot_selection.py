import pandas as pd

from postcovid_eeg.pilot_selection import _balanced_subjects


def test_balanced_selection_by_group() -> None:
    frame = pd.DataFrame(
        {
            "subject_id": ["sub-01", "sub-02", "sub-03", "sub-04"],
            "group_original": ["A", "A", "B", "B"],
            "selection_score": [4, 3, 4, 3],
        }
    )

    selected = _balanced_subjects(frame, "group_original", 2)

    assert set(selected["group_original"]) == {"A", "B"}


def test_balanced_selection_handles_missing_group() -> None:
    frame = pd.DataFrame(
        {
            "subject_id": ["sub-01", "sub-02", "sub-03"],
            "group_original": [pd.NA, pd.NA, pd.NA],
            "selection_score": [3, 2, 1],
        }
    )

    selected = _balanced_subjects(frame, "group_original", 2)

    assert selected["subject_id"].tolist() == ["sub-01", "sub-02"]
