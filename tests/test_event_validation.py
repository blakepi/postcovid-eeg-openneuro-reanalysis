from postcovid_eeg.event_validation import (
    audit_event_labels,
    identify_candidate_intertrial_windows,
    infer_ds007605_pvt_candidates,
    infer_ds007823_condition_candidates,
)


def test_eyes_open_closed_detection() -> None:
    status = infer_ds007823_condition_candidates(["eyes_closed", "eyes_open"])

    assert status["eyes_closed"] == "supported"
    assert status["eyes_open"] == "supported"


def test_pvt_trial_detection_marks_response_review() -> None:
    status = infer_ds007605_pvt_candidates(["Trial start", "BP"], task="pvt")

    assert status["pvt_trials"] == "supported"
    assert status["pvt_responses"] == "partly_supported"


def test_intertrial_window_gap_detection() -> None:
    info = identify_candidate_intertrial_windows([0, 2, 8], min_gap_sec=4)

    assert info["has_candidate_windows"]


def test_audit_event_labels_returns_review_rows() -> None:
    frame = audit_event_labels(
        dataset="ds007605",
        subject_id="sub-01",
        task="pvt",
        run="",
        observed_labels=["Trial start"],
        has_participant_rt=True,
        intertrial_gap_info={"has_candidate_windows": False, "max_gap_sec": 0},
    )

    assert "pvt_reaction_time" in set(frame["condition_or_component"])
