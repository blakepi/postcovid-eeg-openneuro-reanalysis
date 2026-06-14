import mne
import numpy as np

from postcovid_eeg.ds007823_conditions import (
    audit_ds007823_condition_segments,
    infer_eyes_closed_open_segments,
)


def test_ds007823_condition_duration_support() -> None:
    info = mne.create_info(["Cz"], sfreq=100, ch_types=["eeg"])
    raw = mne.io.RawArray(np.zeros((1, 1000)), info, verbose="ERROR")
    raw.set_annotations(
        mne.Annotations(
            onset=[0, 5],
            duration=[4, 3],
            description=["eyes_closed", "eyes_open"],
        )
    )

    audit = infer_eyes_closed_open_segments(
        raw,
        min_duration_sec={"eyes_closed": 2, "eyes_open": 2, "recovery": 1},
    )

    assert set(audit.loc[audit["support_status"] == "supported", "condition"]) >= {
        "eyes_closed",
        "eyes_open",
    }


def test_phase3b_condition_audit_uses_only_approved_labels() -> None:
    info = mne.create_info(["Cz"], sfreq=100, ch_types=["eeg"])
    raw = mne.io.RawArray(np.zeros((1, 1000)), info, verbose="ERROR")
    raw.set_annotations(
        mne.Annotations(
            onset=[0, 5],
            duration=[4, 3],
            description=["eyes_closed", "eyes_open"],
        )
    )
    semantic_lock = {
        "condition_semantics": {
            "eyes_closed": {
                "approved": True,
                "approved_labels": ["eyes_closed"],
                "minimum_condition_duration_sec": 2,
            },
            "eyes_open": {"approved": False, "approved_labels": []},
            "recovery": {"approved": False, "approved_labels": []},
        }
    }

    audit = audit_ds007823_condition_segments(
        raw=raw,
        subject_id="sub-test",
        raw_file="sub-test.edf",
        semantic_lock=semantic_lock,
        conditions=("eyes_closed", "eyes_open", "recovery"),
    )

    assert audit.loc[audit["condition"] == "eyes_closed", "condition_status"].iloc[0] == "supported"
    assert (
        audit.loc[audit["condition"] == "eyes_open", "condition_status"].iloc[0]
        == "human_review_required"
    )
