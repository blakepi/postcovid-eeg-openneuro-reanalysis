"""Readiness status helpers for Phase 4A QC review."""

# ruff: noqa: E501

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

READY_FOR_REVIEW = "ready_for_later_modeling_review"
CONDITIONAL_READY = "conditional_ready_needs_human_review"
NEEDS_EXCLUSION = "needs_exclusion_or_special_handling"
NEEDS_CODE_FIX = "needs_code_fix"
NOT_READY = "not_ready"
PROXY_ONLY = "proxy_only"
DEFER = "defer"

FEATURE_READY = "ready_for_later_modeling_review"
FEATURE_PROXY_ONLY = "proxy_only_do_not_model_yet"
FEATURE_NEEDS_REVIEW = "needs_review"
FEATURE_NOT_READY = "not_ready"


def _as_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def _as_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "y"}


def assign_subject_condition_readiness(
    row: Mapping[str, Any],
    *,
    minimum_effective_clean_seconds_primary: float = 60.0,
    minimum_effective_clean_seconds_relaxed: float = 30.0,
) -> dict[str, str]:
    """Map one subject-condition QC row to a non-inferential readiness status."""

    raw_loaded = _as_bool(row.get("raw_loaded", True))
    support_status = str(row.get("condition_support_status", "")).strip()
    qc_status = str(row.get("qc_status", row.get("preprocessing_status", ""))).strip()
    clean_seconds = _as_float(row.get("effective_clean_data_seconds"))
    if not raw_loaded:
        return {"readiness_status": NOT_READY, "readiness_reason": "raw file did not load"}
    if support_status == "missing_approved_label" or qc_status == "missing_approved_label":
        return {"readiness_status": "missing_approved_label", "readiness_reason": "approved condition label is absent"}
    if support_status == "insufficient_condition_duration" or qc_status == "insufficient_condition_duration":
        return {"readiness_status": "insufficient_condition_duration", "readiness_reason": "condition duration is below the approved minimum"}
    if qc_status == "preprocessing_failed":
        return {"readiness_status": "preprocessing_failed", "readiness_reason": "preprocessing failed for this row"}
    if qc_status == "too_many_rejected_epochs":
        return {"readiness_status": "too_many_rejected_epochs", "readiness_reason": "rejected epoch fraction exceeded the technical threshold"}
    if qc_status == "too_many_bad_channels":
        return {"readiness_status": NOT_READY, "readiness_reason": "bad channel fraction exceeded the technical threshold"}
    if qc_status == "insufficient_clean_data":
        return {"readiness_status": "insufficient_clean_data", "readiness_reason": "effective clean data seconds are below the primary threshold"}
    if qc_status == "pass" and clean_seconds >= minimum_effective_clean_seconds_primary:
        return {"readiness_status": READY_FOR_REVIEW, "readiness_reason": "passed technical QC for later human modeling review"}
    if qc_status == "pass" and clean_seconds >= minimum_effective_clean_seconds_relaxed:
        return {"readiness_status": CONDITIONAL_READY, "readiness_reason": "passed relaxed clean-time threshold but needs human review"}
    return {"readiness_status": NOT_READY, "readiness_reason": qc_status or support_status or "row is not technically ready"}


def assign_feature_readiness_status(
    *,
    feature_family: str,
    feature_status: str,
    missing_rows: int = 0,
) -> str:
    """Classify one feature family/status combination for future review."""

    family = str(feature_family)
    status = str(feature_status)
    if family == "aperiodic_proxy" or status == "aperiodic_readiness_only":
        return FEATURE_PROXY_ONLY
    if missing_rows:
        return FEATURE_NEEDS_REVIEW
    if status == "computed":
        return FEATURE_READY
    if status in {"failed", "missing"}:
        return FEATURE_NOT_READY
    return FEATURE_NEEDS_REVIEW


def assign_modeling_component_readiness(
    component: str,
    *,
    status: str,
    evidence: str,
    blockers: str = "",
    recommended_next_action: str = "human review before modeling",
    notes: str = "",
) -> dict[str, str]:
    """Return one Phase 4B/5 readiness-matrix row."""

    return {
        "component": component,
        "status": status,
        "evidence": evidence,
        "blockers": blockers,
        "recommended_next_action": recommended_next_action,
        "notes": notes,
    }


def make_modeling_readiness_matrix(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    """Normalize modeling readiness rows and preserve prompt-required columns."""

    columns = ["component", "status", "evidence", "blockers", "recommended_next_action", "notes"]
    return [{column: str(row.get(column, "")) for column in columns} for row in rows]
