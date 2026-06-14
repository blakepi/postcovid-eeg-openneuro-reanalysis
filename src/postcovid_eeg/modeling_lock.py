"""Modeling-lock validation utilities for Phase 4B and Phase 5A."""

# ruff: noqa: E501

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import pandas as pd

from postcovid_eeg.config import load_yaml, resolve_project_path
from postcovid_eeg.ds007823_semantics import semantic_lock_hash


class ModelingLockError(RuntimeError):
    """Raised when modeling lock boundaries are violated."""


def load_modeling_lock(path: str | Path) -> dict[str, Any]:
    """Load a modeling lock YAML file."""

    return load_yaml(resolve_project_path(path))


def compute_file_hash(path: str | Path) -> str:
    """Return a short SHA256 hash for an input file."""

    target = resolve_project_path(path)
    digest = hashlib.sha256()
    with target.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()[:16]


def assert_no_inference_permission(lock: dict[str, Any]) -> None:
    """Fail when the Phase 4B lock permits inference or forbidden processing."""

    permissions = lock.get("permissions", {})
    scope = lock.get("approved_analysis_scope", {})
    forbidden_true = {
        "run_inferential_statistics": permissions.get("run_inferential_statistics"),
        "compute_group_effect_sizes": permissions.get("compute_group_effect_sizes"),
        "compute_p_values": permissions.get("compute_p_values"),
        "run_classifiers": permissions.get("run_classifiers"),
        "process_ds007605": permissions.get("process_ds007605"),
        "run_cross_dataset_convergence": permissions.get("run_cross_dataset_convergence"),
    }
    errors = [key for key, value in forbidden_true.items() if bool(value)]
    if str(scope.get("recovery", "deferred")) != "deferred":
        errors.append("recovery")
    if str(scope.get("aperiodic_proxy_modeling", "forbidden")) != "forbidden":
        errors.append("aperiodic_proxy_modeling")
    if errors:
        raise ModelingLockError("Phase 4B modeling lock enables forbidden behavior: " + ", ".join(errors))


def validate_modeling_lock(lock: dict[str, Any], semantic_lock: dict[str, Any]) -> list[str]:
    """Validate the pre-inference Phase 4B modeling lock against the semantic lock."""

    warnings: list[str] = []
    errors: list[str] = []
    if lock.get("phase") != "4B":
        errors.append("modeling lock phase must be 4B")
    if lock.get("dataset") != "ds007823":
        errors.append("modeling lock dataset must be ds007823")
    if lock.get("status") != "pending_human_modeling_approval":
        errors.append("modeling lock must remain pending_human_modeling_approval")
    if semantic_lock.get("status") != "human_approved":
        errors.append("semantic lock must be human_approved")
    permissions = semantic_lock.get("phase3b_permissions", {})
    for key in ("allow_inferential_statistics", "allow_ds007605_processing", "allow_cross_dataset_convergence"):
        if bool(permissions.get(key)):
            errors.append(f"semantic lock {key} must remain false")
    try:
        assert_no_inference_permission(lock)
    except ModelingLockError as exc:
        errors.append(str(exc))
    source_hash = lock.get("source_semantic_lock_hash")
    current_hash = semantic_lock_hash(semantic_lock)
    if source_hash and source_hash != current_hash:
        warnings.append(f"modeling lock source hash {source_hash} differs from current {current_hash}")
    if errors:
        raise ModelingLockError("; ".join(errors))
    return warnings


def write_lock_validation_table(
    lock: dict[str, Any],
    semantic_lock: dict[str, Any],
    warnings: list[str],
    output_path: str | Path,
) -> pd.DataFrame:
    """Write the Phase 4B lock validation table."""

    permissions = semantic_lock.get("phase3b_permissions", {})
    approval = semantic_lock.get("approval", {})
    conditions = semantic_lock.get("condition_semantics", {})
    frame = pd.DataFrame(
        [
            {
                "dataset": "ds007823",
                "phase": "4B",
                "semantic_lock_hash": semantic_lock_hash(semantic_lock),
                "status": semantic_lock.get("status"),
                "group_mapping_approved": bool(approval.get("group_mapping_approved")),
                "condition_mapping_approved": bool(approval.get("condition_mapping_approved")),
                "recovery_approved": bool(conditions.get("recovery", {}).get("approved")),
                "full_raw_download_permission": bool(permissions.get("allow_full_ds007823_raw_download")),
                "full_preprocessing_permission": bool(permissions.get("allow_full_ds007823_preprocessing")),
                "full_feature_extraction_permission": bool(permissions.get("allow_full_ds007823_feature_extraction")),
                "inferential_statistics_permission": bool(permissions.get("allow_inferential_statistics")) or bool(lock.get("permissions", {}).get("run_inferential_statistics")),
                "ds007605_permission": bool(permissions.get("allow_ds007605_processing")) or bool(lock.get("permissions", {}).get("process_ds007605")),
                "cross_dataset_permission": bool(permissions.get("allow_cross_dataset_convergence")) or bool(lock.get("permissions", {}).get("run_cross_dataset_convergence")),
                "phase4b_status": lock.get("status"),
                "warnings": "; ".join(warnings),
            }
        ]
    )
    output = resolve_project_path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)
    return frame


def _approval_value(modeling_lock: dict[str, Any], approval_key: str, permission_key: str | None = None) -> Any:
    approval = modeling_lock.get("approval") or {}
    permissions = modeling_lock.get("permissions") or {}
    if approval_key in approval:
        return approval.get(approval_key)
    if permission_key:
        return permissions.get(permission_key)
    return None


def validate_modeling_lock_for_phase5a(
    modeling_lock: dict[str, Any],
    semantic_lock: dict[str, Any],
) -> list[str]:
    """Validate that Phase 5A inference has explicit human approval."""

    errors: list[str] = []
    approval = modeling_lock.get("approval") or {}
    scope = modeling_lock.get("analysis_scope") or modeling_lock.get("approved_analysis_scope") or {}
    approved_conditions = modeling_lock.get("approved_conditions") or {}
    semantic_permissions = semantic_lock.get("phase3b_permissions", {})
    if semantic_lock.get("status") != "human_approved":
        errors.append("semantic lock is not human_approved")
    if modeling_lock.get("status") != "human_modeling_approved":
        errors.append("modeling lock is not human_modeling_approved")
    required_true = {
        "modeling_approval": _approval_value(modeling_lock, "modeling_approval"),
        "inference_permission": _approval_value(modeling_lock, "inference_permission", "run_inferential_statistics"),
        "p_values_permission": _approval_value(modeling_lock, "p_values_permission", "compute_p_values"),
        "effect_sizes_permission": _approval_value(modeling_lock, "effect_sizes_permission", "compute_group_effect_sizes"),
        "confidence_intervals_permission": _approval_value(modeling_lock, "confidence_intervals_permission", "compute_confidence_intervals"),
        "fdr_correction_permission": _approval_value(modeling_lock, "fdr_correction_permission", "compute_fdr_q_values"),
        "ds007823_permission": _approval_value(modeling_lock, "ds007823_permission"),
    }
    for key, value in required_true.items():
        if not bool(value):
            errors.append(f"{key} is not true")
    forbidden_true = {
        "classifiers_permission": approval.get("classifier_permission", approval.get("classifiers_permission", modeling_lock.get("permissions", {}).get("run_classifiers"))),
        "ds007605_permission": approval.get("ds007605_permission", modeling_lock.get("permissions", {}).get("process_ds007605")),
        "cross_dataset_permission": approval.get("cross_dataset_permission", modeling_lock.get("permissions", {}).get("run_cross_dataset_convergence")),
        "recovery_permission": approval.get("recovery_modeling_permission", approval.get("recovery_permission", modeling_lock.get("permissions", {}).get("analyze_recovery"))),
        "aperiodic_proxy_modeling_permission": approval.get("aperiodic_proxy_modeling_permission", modeling_lock.get("permissions", {}).get("model_aperiodic_proxy")),
        "symptom_covariate_modeling_permission": approval.get("symptom_covariate_modeling_permission"),
        "severity_covariate_modeling_permission": approval.get("severity_covariate_modeling_permission"),
        "neurological_phenotype_modeling_permission": approval.get("neurological_phenotype_modeling_permission"),
    }
    for key, value in forbidden_true.items():
        if bool(value):
            errors.append(f"{key} must remain false")
    for key in ("allow_ds007605_processing", "allow_cross_dataset_convergence", "allow_recovery_feature_extraction"):
        if bool(semantic_permissions.get(key)):
            errors.append(f"semantic lock {key} must remain false")
    if approved_conditions.get("eyes_closed", {}).get("approved") is not True:
        errors.append("eyes_closed approval is not true")
    if approved_conditions.get("eyes_open", {}).get("approved") is not True:
        errors.append("eyes_open approval is not true")
    if bool(approved_conditions.get("recovery", {}).get("approved")):
        errors.append("recovery approved condition must remain false")
    excluded_conditions = set(scope.get("excluded_conditions", []))
    if "recovery" not in excluded_conditions and scope.get("recovery") != "deferred":
        errors.append("recovery is not excluded/deferred")
    if not bool(scope.get("exclude_aperiodic_proxy", True)) and scope.get("aperiodic_proxy_modeling") != "forbidden":
        errors.append("aperiodic proxy modeling is not forbidden")
    if errors:
        raise ModelingLockError("; ".join(errors))
    return []


def make_modeling_lock_validation_record(
    modeling_lock: dict[str, Any],
    semantic_lock: dict[str, Any],
    *,
    validation_error: str = "",
) -> dict[str, Any]:
    """Create one Phase 5A modeling-lock validation record."""

    approval = modeling_lock.get("approval") or {}
    permissions = modeling_lock.get("permissions") or {}
    return {
        "dataset": "ds007823",
        "phase": "5A",
        "semantic_lock_status": semantic_lock.get("status"),
        "modeling_lock_status": modeling_lock.get("status"),
        "inference_permission": bool(approval.get("inference_permission", permissions.get("run_inferential_statistics"))),
        "p_values_permission": bool(approval.get("p_values_permission", permissions.get("compute_p_values"))),
        "effect_sizes_permission": bool(approval.get("effect_sizes_permission", permissions.get("compute_group_effect_sizes"))),
        "confidence_intervals_permission": bool(approval.get("confidence_intervals_permission", permissions.get("compute_confidence_intervals"))),
        "fdr_correction_permission": bool(approval.get("fdr_correction_permission", permissions.get("compute_fdr_q_values"))),
        "ds007823_permission": bool(approval.get("ds007823_permission")),
        "ds007605_permission": bool(approval.get("ds007605_permission", permissions.get("process_ds007605"))),
        "cross_dataset_permission": bool(approval.get("cross_dataset_permission", permissions.get("run_cross_dataset_convergence"))),
        "classifiers_permission": bool(approval.get("classifier_permission", approval.get("classifiers_permission", permissions.get("run_classifiers")))),
        "recovery_permission": bool(approval.get("recovery_modeling_permission", approval.get("recovery_permission", permissions.get("analyze_recovery")))),
        "aperiodic_proxy_modeling_permission": bool(approval.get("aperiodic_proxy_modeling_permission", permissions.get("model_aperiodic_proxy"))),
        "phase5a_status": "approved" if not validation_error else "blocked",
        "validation_error": validation_error,
    }
