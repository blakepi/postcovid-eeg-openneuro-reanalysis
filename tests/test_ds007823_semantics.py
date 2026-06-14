import pytest

from postcovid_eeg.ds007823_semantics import (
    SemanticLockError,
    check_phase3b_permissions,
    get_approved_condition_labels,
    map_ds007823_group_labels,
    validate_ds007823_semantic_lock,
)


def _lock(status: str = "pending_human_review") -> dict:
    return {
        "phase": "3B",
        "dataset": "ds007823",
        "status": status,
        "participant_semantics": {
            "group_source_column": "group",
            "group_label_mapping": {"Control": "control", "Covid": "covid"},
        },
        "condition_semantics": {
            "eyes_closed": {"approved": False, "approved_labels": []},
            "eyes_open": {"approved": False, "approved_labels": []},
            "recovery": {"approved": False, "approved_labels": []},
        },
        "phase3b_permissions": {
            "allow_full_ds007823_raw_download": False,
            "allow_full_ds007823_preprocessing": False,
            "allow_full_ds007823_feature_extraction": False,
            "allow_group_stratified_qc_only": True,
            "allow_inferential_statistics": False,
        },
    }


def test_pending_semantic_lock_blocks_full_processing() -> None:
    lock = _lock()
    validate_ds007823_semantic_lock(lock)

    with pytest.raises(SemanticLockError, match="preprocessing"):
        check_phase3b_permissions(lock, "preprocessing")


def test_approved_semantic_lock_permits_processing() -> None:
    lock = _lock("human_approved")
    lock["condition_semantics"]["eyes_closed"] = {
        "approved": True,
        "approved_labels": ["eyes_closed"],
    }
    lock["condition_semantics"]["eyes_open"] = {
        "approved": True,
        "approved_labels": ["eyes_open"],
    }
    lock["phase3b_permissions"]["allow_full_ds007823_raw_download"] = True
    lock["phase3b_permissions"]["allow_full_ds007823_preprocessing"] = True
    lock["phase3b_permissions"]["allow_full_ds007823_feature_extraction"] = True

    assert check_phase3b_permissions(lock, "preprocessing")


def test_missing_condition_labels_fail_when_condition_marked_approved() -> None:
    lock = _lock("approved")
    lock["condition_semantics"]["eyes_open"] = {"approved": True, "approved_labels": []}

    with pytest.raises(SemanticLockError, match="approved labels"):
        validate_ds007823_semantic_lock(lock)


def test_group_mapping_preserves_original_labels() -> None:
    mapped = map_ds007823_group_labels(["Control", "Covid"], _lock())

    assert mapped["group_original"].tolist() == ["Control", "Covid"]
    assert mapped["group_harmonized"].tolist() == ["control", "covid"]


def test_recovery_is_deferred_by_default() -> None:
    with pytest.raises(SemanticLockError, match="recovery"):
        get_approved_condition_labels(_lock(), "recovery")
