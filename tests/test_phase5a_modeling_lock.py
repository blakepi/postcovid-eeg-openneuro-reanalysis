# ruff: noqa: E501

import pytest

from postcovid_eeg.modeling_lock import ModelingLockError, validate_modeling_lock_for_phase5a


def _semantic() -> dict:
    return {"status": "human_approved", "phase3b_permissions": {"allow_ds007605_processing": False, "allow_cross_dataset_convergence": False, "allow_recovery_feature_extraction": False}}


def _approved_lock() -> dict:
    return {
        "status": "human_modeling_approved",
        "approval": {
            "modeling_approval": True,
            "inference_permission": True,
            "p_values_permission": True,
            "effect_sizes_permission": True,
            "confidence_intervals_permission": True,
            "fdr_correction_permission": True,
            "ds007823_permission": True,
            "classifier_permission": False,
            "ds007605_permission": False,
            "cross_dataset_permission": False,
            "recovery_modeling_permission": False,
            "aperiodic_proxy_modeling_permission": False,
            "symptom_covariate_modeling_permission": False,
            "severity_covariate_modeling_permission": False,
            "neurological_phenotype_modeling_permission": False,
        },
        "approved_conditions": {"eyes_closed": {"approved": True}, "eyes_open": {"approved": True}, "recovery": {"approved": False}},
        "approved_analysis_scope": {"excluded_conditions": ["recovery"], "exclude_aperiodic_proxy": True},
    }


def test_blocked_modeling_lock_prevents_inference() -> None:
    lock = _approved_lock()
    lock["status"] = "pending_human_modeling_approval"
    with pytest.raises(ModelingLockError, match="human_modeling_approved"):
        validate_modeling_lock_for_phase5a(lock, _semantic())


def test_approved_modeling_lock_permits_inference() -> None:
    assert validate_modeling_lock_for_phase5a(_approved_lock(), _semantic()) == []


def test_fdr_permission_is_required() -> None:
    lock = _approved_lock()
    lock["approval"]["fdr_correction_permission"] = False
    with pytest.raises(ModelingLockError, match="fdr_correction_permission"):
        validate_modeling_lock_for_phase5a(lock, _semantic())


def test_ds007605_permission_blocks_phase5a() -> None:
    lock = _approved_lock()
    lock["approval"]["ds007605_permission"] = True
    with pytest.raises(ModelingLockError, match="ds007605"):
        validate_modeling_lock_for_phase5a(lock, _semantic())
