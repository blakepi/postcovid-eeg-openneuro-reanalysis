import pandas as pd

from postcovid_eeg.phase3a_selection import _round_robin_by_stratum


def test_round_robin_selection_respects_cap_and_strata() -> None:
    frame = pd.DataFrame(
        {
            "subject_id": ["s1", "s2", "s3", "s4"],
            "selection_stratum": ["A|F", "A|M", "B|F", "B|M"],
            "selection_score": [3, 3, 3, 3],
            "phase2_pilot_subject": [False, False, False, False],
        }
    )

    selected = _round_robin_by_stratum(frame, 3)

    assert len(selected) == 3
    assert set(selected["selection_stratum"]).issubset(set(frame["selection_stratum"]))
