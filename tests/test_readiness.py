# ruff: noqa: E501

from postcovid_eeg.readiness import assign_subject_condition_readiness


def test_insufficient_clean_data_maps_to_readiness_status() -> None:
    result = assign_subject_condition_readiness(
        {"raw_loaded": True, "condition_support_status": "supported", "qc_status": "insufficient_clean_data"}
    )

    assert result["readiness_status"] == "insufficient_clean_data"


def test_too_many_rejected_epochs_maps_to_readiness_status() -> None:
    result = assign_subject_condition_readiness(
        {"raw_loaded": True, "condition_support_status": "supported", "qc_status": "too_many_rejected_epochs"}
    )

    assert result["readiness_status"] == "too_many_rejected_epochs"


def test_missing_approved_label_maps_to_readiness_status() -> None:
    result = assign_subject_condition_readiness(
        {"raw_loaded": True, "condition_support_status": "missing_approved_label", "qc_status": "missing_approved_label"}
    )

    assert result["readiness_status"] == "missing_approved_label"


def test_preprocessing_failure_maps_to_readiness_status() -> None:
    result = assign_subject_condition_readiness(
        {"raw_loaded": True, "condition_support_status": "supported", "qc_status": "preprocessing_failed"}
    )

    assert result["readiness_status"] == "preprocessing_failed"


def test_passing_row_maps_to_ready_for_later_modeling_review() -> None:
    result = assign_subject_condition_readiness(
        {
            "raw_loaded": True,
            "condition_support_status": "supported",
            "qc_status": "pass",
            "effective_clean_data_seconds": 80.0,
        }
    )

    assert result["readiness_status"] == "ready_for_later_modeling_review"

