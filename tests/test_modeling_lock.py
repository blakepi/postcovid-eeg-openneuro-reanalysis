# ruff: noqa: E501

import pytest

from postcovid_eeg.modeling_lock import ModelingLockError, validate_modeling_lock


def _semantic_lock() -> dict:
    return {
        "status": "human_approved",
        "phase3b_permissions": {
            "allow_inferential_statistics": False,
            "allow_ds007605_processing": False,
            "allow_cross_dataset_convergence": False,
        },
    }


def _modeling_lock() -> dict:
    return {
        "phase": "4B",
        "dataset": "ds007823",
        "status": "pending_human_modeling_approval",
        "permissions": {
            "run_inferential_statistics": False,
            "compute_group_effect_sizes": False,
            "compute_p_values": False,
            "run_classifiers": False,
            "process_ds007605": False,
            "run_cross_dataset_convergence": False,
        },
        "approved_analysis_scope": {
            "recovery": "deferred",
            "aperiodic_proxy_modeling": "forbidden",
        },
    }


def test_inferential_permission_false_passes_phase4b_validation() -> None:
    assert validate_modeling_lock(_modeling_lock(), _semantic_lock()) == []


def test_inferential_permission_true_fails_phase4b_validation() -> None:
    lock = _modeling_lock()
    lock["permissions"]["run_inferential_statistics"] = True
    with pytest.raises(ModelingLockError, match="run_inferential_statistics"):
        validate_modeling_lock(lock, _semantic_lock())


def test_ds007605_permission_true_fails() -> None:
    lock = _modeling_lock()
    lock["permissions"]["process_ds007605"] = True
    with pytest.raises(ModelingLockError, match="process_ds007605"):
        validate_modeling_lock(lock, _semantic_lock())


def test_cross_dataset_permission_true_fails() -> None:
    lock = _modeling_lock()
    lock["permissions"]["run_cross_dataset_convergence"] = True
    with pytest.raises(ModelingLockError, match="run_cross_dataset_convergence"):
        validate_modeling_lock(lock, _semantic_lock())


def test_recovery_modeling_true_fails() -> None:
    lock = _modeling_lock()
    lock["approved_analysis_scope"]["recovery"] = "approved"
    with pytest.raises(ModelingLockError, match="recovery"):
        validate_modeling_lock(lock, _semantic_lock())


def test_aperiodic_proxy_modeling_true_fails() -> None:
    lock = _modeling_lock()
    lock["approved_analysis_scope"]["aperiodic_proxy_modeling"] = "allowed"
    with pytest.raises(ModelingLockError, match="aperiodic_proxy_modeling"):
        validate_modeling_lock(lock, _semantic_lock())
