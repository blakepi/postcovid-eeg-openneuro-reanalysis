"""Semantic-lock helpers for ds007823 Phase 3B."""

# ruff: noqa: E501,I001,F401

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pandas as pd

from postcovid_eeg.config import ConfigError, load_yaml, resolve_project_path


class SemanticLockError(RuntimeError):
    """Raised when Phase 3B semantics are missing, pending, or inconsistent."""


VALID_STATUSES = {"pending_human_review", "approved", "human_approved"}
APPROVED_STATUSES = {"approved", "human_approved"}
PERMISSION_KEYS = {
    "raw_download": "allow_full_ds007823_raw_download",
    "preprocessing": "allow_full_ds007823_preprocessing",
    "feature_extraction": "allow_full_ds007823_feature_extraction",
    "group_stratified_qc_only": "allow_group_stratified_qc_only",
    "inferential_statistics": "allow_inferential_statistics",
    "ds007605_processing": "allow_ds007605_processing",
    "cross_dataset_convergence": "allow_cross_dataset_convergence",
    "recovery_feature_extraction": "allow_recovery_feature_extraction",
    "symptom_covariate_modeling": "allow_symptom_covariate_modeling",
    "severity_covariate_modeling": "allow_severity_covariate_modeling",
}


FORBIDDEN_TRUE_PERMISSIONS = [
    "allow_inferential_statistics",
    "allow_ds007605_processing",
    "allow_cross_dataset_convergence",
    "allow_recovery_feature_extraction",
    "allow_symptom_covariate_modeling",
    "allow_severity_covariate_modeling",
]


def load_ds007823_semantic_lock(
    path: str | Path = "config/ds007823_semantic_lock.yaml",
) -> dict[str, Any]:
    """Load the authoritative ds007823 Phase 3B semantic lock."""

    lock_path = resolve_project_path(path)
    if not lock_path.exists():
        raise SemanticLockError(f"Semantic lock is missing: {lock_path}")
    try:
        return load_yaml(lock_path)
    except ConfigError as exc:
        raise SemanticLockError(str(exc)) from exc


def _condition_labels(condition_config: dict[str, Any]) -> list[str]:
    labels = condition_config.get("approved_event_labels")
    if labels is None:
        labels = condition_config.get("approved_labels", [])
    return [str(label) for label in labels if str(label)]


def is_semantic_lock_approved(lock: dict[str, Any]) -> bool:
    """Return True when the lock is approved for post-review Phase 3B work."""

    return str(lock.get("status")) in APPROVED_STATUSES


def validate_ds007823_semantic_lock(lock: dict[str, Any]) -> list[str]:
    """Validate semantic-lock schema and return warnings for non-blocking fields."""

    errors: list[str] = []
    warnings: list[str] = []
    if lock.get("phase") != "3B":
        errors.append("phase must be '3B'.")
    if lock.get("dataset") != "ds007823":
        errors.append("dataset must be 'ds007823'.")
    status = str(lock.get("status", ""))
    if status not in VALID_STATUSES:
        errors.append("status must be pending_human_review, approved, or human_approved.")

    participant = lock.get("participant_semantics", {})
    if not isinstance(participant, dict):
        errors.append("participant_semantics must be a mapping.")
    elif not participant.get("group_source_column"):
        errors.append("participant_semantics.group_source_column is required.")
    elif not isinstance(participant.get("group_label_mapping"), dict):
        errors.append("participant_semantics.group_label_mapping must be a mapping.")
    else:
        mapping = participant["group_label_mapping"]
        if mapping.get("Control") != "control" or mapping.get("Covid") != "covid":
            errors.append("group mapping must include Control -> control and Covid -> covid.")

    condition_semantics = lock.get("condition_semantics", {})
    if not isinstance(condition_semantics, dict):
        errors.append("condition_semantics must be a mapping.")
    else:
        for condition in ("eyes_closed", "eyes_open", "recovery"):
            condition_config = condition_semantics.get(condition)
            if not isinstance(condition_config, dict):
                errors.append(f"condition_semantics.{condition} must be a mapping.")
                continue
            labels = _condition_labels(condition_config)
            if condition_config.get("approved") and not labels:
                errors.append(f"{condition} is approved but approved labels are empty.")
            if condition in {"eyes_closed", "eyes_open"} and is_semantic_lock_approved(lock):
                expected = condition
                if expected not in labels:
                    errors.append(f"{condition} must approve exact event label {expected}.")
            if condition == "recovery" and condition_config.get("approved"):
                errors.append("recovery must remain deferred in Phase 3B.")
            if not condition_config.get("approved"):
                warnings.append(f"{condition} is not approved for Phase 3B extraction.")

    permissions = lock.get("phase3b_permissions", {})
    if not isinstance(permissions, dict):
        errors.append("phase3b_permissions must be a mapping.")
    else:
        for key in FORBIDDEN_TRUE_PERMISSIONS:
            if permissions.get(key):
                errors.append(f"{key} must be false in Phase 3B.")
        if not is_semantic_lock_approved(lock):
            for key in (
                "allow_full_ds007823_preprocessing",
                "allow_full_ds007823_feature_extraction",
            ):
                if permissions.get(key):
                    errors.append(f"{key} cannot be true while status is not approved.")
        elif not all(
            permissions.get(key)
            for key in (
                "allow_full_ds007823_raw_download",
                "allow_full_ds007823_preprocessing",
                "allow_full_ds007823_feature_extraction",
            )
        ):
            errors.append("approved Phase 3B lock must enable raw, preprocessing, and features.")

    if errors:
        raise SemanticLockError("; ".join(errors))
    return warnings


def get_approved_condition_labels(lock: dict[str, Any], condition: str) -> list[str]:
    """Return approved labels for one condition or fail loudly."""

    condition_config = lock.get("condition_semantics", {}).get(condition, {})
    if not condition_config.get("approved"):
        raise SemanticLockError(f"{condition} is not approved in the semantic lock.")
    labels = _condition_labels(condition_config)
    if not labels:
        raise SemanticLockError(f"{condition} has no approved labels in the semantic lock.")
    return labels


def map_ds007823_group_labels(labels: pd.Series | list[str], lock: dict[str, Any]) -> pd.DataFrame:
    """Map ds007823 group labels while preserving original labels."""

    mapping = lock.get("participant_semantics", {}).get("group_label_mapping", {})
    if not isinstance(mapping, dict) or not mapping:
        mapping = lock.get("group_semantics", {}).get("label_mapping", {})
    if not isinstance(mapping, dict) or not mapping:
        raise SemanticLockError("group label mapping is missing or empty.")
    series = pd.Series(labels, dtype="string")
    mapped = series.map(mapping)
    missing = sorted(series[mapped.isna()].dropna().astype(str).unique().tolist())
    if missing:
        raise SemanticLockError(f"Unmapped ds007823 group labels: {missing}")
    return pd.DataFrame({"group_original": series, "group_harmonized": mapped.astype("string")})


def check_phase3b_permissions(lock: dict[str, Any], action: str) -> bool:
    """Check whether a Phase 3B action is allowed by the semantic lock."""

    validate_ds007823_semantic_lock(lock)
    if action not in PERMISSION_KEYS:
        raise SemanticLockError(f"Unknown Phase 3B permission action: {action}")
    if action in {
        "inferential_statistics",
        "ds007605_processing",
        "cross_dataset_convergence",
        "recovery_feature_extraction",
        "symptom_covariate_modeling",
        "severity_covariate_modeling",
    }:
        raise SemanticLockError(f"{action} is forbidden in Phase 3B.")
    if action in {"raw_download", "preprocessing", "feature_extraction"} and not is_semantic_lock_approved(lock):
        raise SemanticLockError(f"{action} requires semantic lock status human_approved.")
    allowed = bool(lock.get("phase3b_permissions", {}).get(PERMISSION_KEYS[action], False))
    if not allowed:
        raise SemanticLockError(f"{action} is not enabled by config/ds007823_semantic_lock.yaml.")
    return True


def semantic_lock_hash(lock: dict[str, Any]) -> str:
    """Return a stable short hash for a semantic-lock mapping."""

    payload = json.dumps(lock, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:16]


def semantic_lock_audit_row(lock: dict[str, Any]) -> dict[str, Any]:
    """Build a one-row audit summary for reports and tables."""

    warnings = validate_ds007823_semantic_lock(lock)
    conditions = lock.get("condition_semantics", {})
    permissions = lock.get("phase3b_permissions", {})
    eyes_closed = conditions.get("eyes_closed", {})
    eyes_open = conditions.get("eyes_open", {})
    recovery = conditions.get("recovery", {})
    return {
        "dataset": lock.get("dataset"),
        "phase": lock.get("phase"),
        "status": lock.get("status"),
        "approved_by": lock.get("approved_by") or lock.get("reviewed_by"),
        "approval_date": lock.get("approval_date") or lock.get("review_date"),
        "semantic_lock_hash": semantic_lock_hash(lock),
        "group_mapping_approved": bool(lock.get("approval", {}).get("group_mapping_approved")),
        "eyes_closed_approved": bool(eyes_closed.get("approved")),
        "eyes_closed_labels": ";".join(_condition_labels(eyes_closed)),
        "eyes_open_approved": bool(eyes_open.get("approved")),
        "eyes_open_labels": ";".join(_condition_labels(eyes_open)),
        "recovery_approved": bool(recovery.get("approved")),
        "raw_download_allowed": bool(permissions.get("allow_full_ds007823_raw_download")),
        "preprocessing_allowed": bool(permissions.get("allow_full_ds007823_preprocessing")),
        "feature_extraction_allowed": bool(permissions.get("allow_full_ds007823_feature_extraction")),
        "inferential_statistics_allowed": bool(permissions.get("allow_inferential_statistics")),
        "ds007605_processing_allowed": bool(permissions.get("allow_ds007605_processing")),
        "cross_dataset_convergence_allowed": bool(permissions.get("allow_cross_dataset_convergence")),
        "warnings": "; ".join(warnings),
    }

