"""Phase 4A full-cohort ds007823 QC review helpers."""

# ruff: noqa: E501,E712

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import pandas as pd

from postcovid_eeg.config import resolve_project_path
from postcovid_eeg.ds007823_semantics import semantic_lock_hash
from postcovid_eeg.readiness import assign_subject_condition_readiness

NOTICE = "technical_qc_audit_only_not_biological_inference"


class Phase4AValidationError(RuntimeError):
    """Raised when Phase 4A lock or boundary checks fail."""


def _bool_series(frame: pd.DataFrame, column: str) -> pd.Series:
    if column not in frame:
        return pd.Series(False, index=frame.index)
    series = frame[column]
    if pd.api.types.is_bool_dtype(series):
        return series.fillna(False).astype(bool)
    return series.fillna(False).astype(str).str.lower().isin({"true", "1", "yes", "y"})


def _path_contains_ds007605(values: pd.Series) -> int:
    return int(values.fillna("").astype(str).str.contains("ds007605", case=False).sum())


def validate_required_columns(frame: pd.DataFrame, required: Sequence[str], table_name: str) -> None:
    """Fail clearly when a required Phase 4A input schema is incomplete."""

    missing = [column for column in required if column not in frame.columns]
    if missing:
        joined = ", ".join(missing)
        raise ValueError(f"{table_name} is missing required columns: {joined}")


def validate_phase4a_boundaries(config: Mapping[str, Any], lock: Mapping[str, Any]) -> None:
    """Validate the human lock and no-inference/no-ds007605 Phase 4A boundaries."""

    errors: list[str] = []
    if str(lock.get("status")) != "human_approved":
        errors.append("semantic lock status must be human_approved")
    permissions = config.get("permissions", {})
    for key in (
        "allow_inferential_statistics",
        "allow_group_effect_estimation",
        "allow_feature_group_comparison",
        "allow_ds007605_processing",
        "allow_cross_dataset_analysis",
    ):
        if bool(permissions.get(key, False)):
            errors.append(f"{key} must be false for Phase 4A")
    lock_permissions = lock.get("phase3b_permissions", {})
    for key in (
        "allow_inferential_statistics",
        "allow_ds007605_processing",
        "allow_cross_dataset_convergence",
    ):
        if bool(lock_permissions.get(key, False)):
            errors.append(f"semantic lock {key} must remain false")
    for name, value in config.get("inputs", {}).items():
        if "ds007605" in str(value).lower():
            errors.append(f"Phase 4A input {name} points to ds007605")
    if errors:
        raise Phase4AValidationError("; ".join(errors))


def load_phase3b_outputs(config: Mapping[str, Any]) -> dict[str, pd.DataFrame]:
    """Load the Phase 3B tables used by Phase 4A."""

    inputs = config.get("inputs", {})
    outputs = {}
    for key in ("raw_download_manifest", "raw_reading_audit", "preprocessing_qc", "feature_table"):
        path = resolve_project_path(str(inputs[key]))
        outputs[key] = pd.read_csv(path) if path.exists() else pd.DataFrame()
    return outputs


def audit_raw_download_manifest(
    manifest: pd.DataFrame,
    *,
    raw_git_status: str = "not_checked",
) -> pd.DataFrame:
    """Audit ds007823 raw download completeness and raw-data safety."""

    validate_required_columns(
        manifest,
        ["dataset", "subject_id", "relative_path", "local_path", "size_bytes"],
        "raw download manifest",
    )
    primary = manifest[_bool_series(manifest, "primary_raw_file")]
    raw_like = manifest[_bool_series(manifest, "raw_like")]
    path_columns = [column for column in ["relative_path", "local_path", "source_url"] if column in manifest]
    all_paths = manifest[path_columns].astype(str).agg(" ".join, axis=1)
    total_size_gb = pd.to_numeric(manifest["size_bytes"], errors="coerce").fillna(0).sum() / 1024**3
    normalized_paths = primary["local_path"].astype(str).str.replace("\\\\", "/")
    approved_raw_path_rows = int(normalized_paths.str.contains("data/raw/ds007823", case=False).sum())
    rows = [
        {
            "check_name": "dataset_only_ds007823",
            "status": "pass" if set(manifest["dataset"].dropna().astype(str)) == {"ds007823"} else "fail",
            "evidence": ";".join(sorted(manifest["dataset"].dropna().astype(str).unique())),
            "notes": "Phase 4A must not include ds007605 rows.",
        },
        {
            "check_name": "subject_count",
            "status": "pass" if int(primary["subject_id"].nunique()) == 169 else "review",
            "evidence": str(int(primary["subject_id"].nunique())),
            "notes": "Expected 169 primary raw subjects.",
        },
        {
            "check_name": "primary_raw_file_count",
            "status": "pass" if len(primary) == 169 else "review",
            "evidence": str(len(primary)),
            "notes": "Expected 169 primary raw EDF/raw-like files.",
        },
        {
            "check_name": "raw_like_file_count",
            "status": "pass" if len(raw_like) == 169 else "review",
            "evidence": str(len(raw_like)),
            "notes": "Expected 169 raw-like files.",
        },
        {
            "check_name": "no_ds007605_paths",
            "status": "pass" if _path_contains_ds007605(all_paths) == 0 else "fail",
            "evidence": str(_path_contains_ds007605(all_paths)),
            "notes": "No ds007605 path strings are allowed in Phase 4A inputs.",
        },
        {
            "check_name": "total_manifest_size_gb",
            "status": "pass" if 0.9 <= total_size_gb <= 1.3 else "review",
            "evidence": f"{total_size_gb:.3f}",
            "notes": "Expected approximately 1.075 GB from Phase 3B.",
        },
        {
            "check_name": "primary_raw_files_under_approved_path",
            "status": "pass" if approved_raw_path_rows == len(primary) else "review",
            "evidence": f"{approved_raw_path_rows}/{len(primary)}",
            "notes": "Primary raw files should remain under data/raw/ds007823.",
        },
        {
            "check_name": "raw_files_git_ignored",
            "status": "pass" if "!! data/raw/ds007823/" in raw_git_status.replace("\\", "/") else "review",
            "evidence": raw_git_status,
            "notes": "Raw files must remain ignored by git and not copied into docs/results.",
        },
    ]
    return pd.DataFrame(rows)


def audit_raw_reading(raw: pd.DataFrame) -> pd.DataFrame:
    """Audit Phase 3B raw reading success and plausible metadata."""

    validate_required_columns(
        raw,
        ["dataset", "subject_id", "load_success", "sfreq", "duration_sec", "n_eeg_channels"],
        "raw reading audit",
    )
    loaded = int(_bool_series(raw, "load_success").sum())
    failed = int(len(raw) - loaded)
    sfreqs = sorted(pd.to_numeric(raw["sfreq"], errors="coerce").dropna().unique().tolist())
    eeg_counts = sorted(pd.to_numeric(raw["n_eeg_channels"], errors="coerce").dropna().unique().tolist())
    durations = pd.to_numeric(raw["duration_sec"], errors="coerce")
    rows = [
        {"check_name": "rows", "status": "pass" if len(raw) == 169 else "review", "evidence": str(len(raw)), "notes": "Expected 169 raw reading rows."},
        {"check_name": "loaded", "status": "pass" if loaded == 169 else "fail", "evidence": str(loaded), "notes": "All primary raw files should load."},
        {"check_name": "failed_loads", "status": "pass" if failed == 0 else "fail", "evidence": str(failed), "notes": "Failed loads require review."},
        {"check_name": "sampling_frequency", "status": "pass" if sfreqs == [200.0] else "review", "evidence": str(sfreqs), "notes": "Expected 200 Hz."},
        {"check_name": "eeg_channel_counts", "status": "pass" if set(eeg_counts) <= {21, 22} else "review", "evidence": str(eeg_counts), "notes": "Expected 21 or 22 EEG channels."},
        {"check_name": "duration_range_sec", "status": "pass" if durations.min() >= 240 and durations.max() <= 1300 else "review", "evidence": f"{durations.min()} to {durations.max()}", "notes": "Duration plausibility check only."},
    ]
    return pd.DataFrame(rows)


def make_condition_attrition_table(qc: pd.DataFrame) -> pd.DataFrame:
    """Summarize subject-condition attrition by condition."""

    validate_required_columns(qc, ["condition", "condition_support_status", "qc_status", "subject_id"], "preprocessing QC")
    statuses = [
        "insufficient_condition_duration",
        "missing_approved_label",
        "preprocessing_failed",
        "insufficient_clean_data",
        "too_many_rejected_epochs",
        "too_many_bad_channels",
        "pass",
    ]
    rows = []
    for condition, frame in qc.groupby("condition", dropna=False):
        counts = frame["qc_status"].fillna("").astype(str).value_counts().to_dict()
        rows.append(
            {
                "condition": condition,
                "expected_subject_condition_rows": int(frame["subject_id"].nunique()),
                "rows": len(frame),
                "supported_rows": int((frame["condition_support_status"] == "supported").sum()),
                **{status: int(counts.get(status, 0)) for status in statuses},
                "notes": "technical QC audit only, not biological inference",
            }
        )
    return pd.DataFrame(rows)


def validate_clean_time_invariants(qc: pd.DataFrame, *, tolerance_sec: float = 1.0) -> pd.DataFrame:
    """Return row-level official clean-time invariant checks."""

    required = ["dataset", "subject_id", "condition", "effective_clean_data_seconds"]
    required += ["condition_duration_sec", "raw_duration_sec"]
    validate_required_columns(qc, required, "preprocessing QC")
    rows = []
    for _, row in qc.iterrows():
        effective = pd.to_numeric(pd.Series([row.get("effective_clean_data_seconds")]), errors="coerce").iloc[0]
        condition_duration = pd.to_numeric(pd.Series([row.get("condition_duration_sec")]), errors="coerce").iloc[0]
        raw_duration = pd.to_numeric(pd.Series([row.get("raw_duration_sec")]), errors="coerce").iloc[0]
        nonnegative = bool(pd.notna(effective) and effective >= 0)
        lte_condition = bool(pd.isna(condition_duration) or effective <= condition_duration + tolerance_sec)
        lte_raw = bool(pd.isna(raw_duration) or effective <= raw_duration + tolerance_sec)
        rows.append(
            {
                "dataset": row.get("dataset"),
                "subject_id": row.get("subject_id"),
                "condition": row.get("condition"),
                "effective_clean_data_seconds": effective,
                "condition_duration_sec": condition_duration,
                "raw_duration_sec": raw_duration,
                "retained_epoch_seconds_naive": row.get("retained_epoch_seconds_naive", ""),
                "effective_nonnegative": nonnegative,
                "effective_lte_condition_duration": lte_condition,
                "effective_lte_raw_duration": lte_raw,
                "invariant_pass": bool(nonnegative and lte_condition and lte_raw),
                "official_clean_time_metric": "effective_clean_data_seconds",
                "notes": "retained_epoch_seconds_naive is audit-only and not the official metric",
            }
        )
    return pd.DataFrame(rows)


def make_subject_condition_readiness_table(
    qc: pd.DataFrame,
    raw: pd.DataFrame,
    *,
    minimum_effective_clean_seconds_primary: float = 60.0,
    minimum_effective_clean_seconds_relaxed: float = 30.0,
) -> pd.DataFrame:
    """Build the critical subject-condition readiness table for human review."""

    if "load_success" in raw:
        raw_status = raw[["subject_id", "load_success"]].rename(columns={"load_success": "raw_loaded"})
    else:
        raw_status = pd.DataFrame(columns=["subject_id", "raw_loaded"])
    merged = qc.merge(raw_status, on="subject_id", how="left")
    merged["raw_loaded"] = merged["raw_loaded"].fillna(False)
    readiness = merged.apply(
        lambda row: assign_subject_condition_readiness(
            row.to_dict(),
            minimum_effective_clean_seconds_primary=minimum_effective_clean_seconds_primary,
            minimum_effective_clean_seconds_relaxed=minimum_effective_clean_seconds_relaxed,
        ),
        axis=1,
        result_type="expand",
    )
    merged = pd.concat([merged, readiness], axis=1)
    merged["condition_supported"] = merged["condition_support_status"].astype(str).eq("supported")
    merged["qc_pass"] = merged["qc_status"].astype(str).eq("pass")
    merged["preprocessing_status"] = merged["qc_status"]
    merged["notes"] = "technical QC audit only, not biological inference"
    columns = [
        "dataset",
        "subject_id",
        "condition",
        "group_original",
        "group_harmonized",
        "sex",
        "raw_loaded",
        "condition_supported",
        "condition_support_status",
        "preprocessing_status",
        "qc_pass",
        "effective_clean_data_seconds",
        "condition_duration_sec",
        "raw_duration_sec",
        "rejected_epoch_fraction",
        "bad_channel_fraction",
        "n_epochs_total",
        "n_epochs_retained",
        "readiness_status",
        "readiness_reason",
        "notes",
    ]
    return merged[[column for column in columns if column in merged.columns]].copy()


def make_qc_attrition_summary(qc: pd.DataFrame, dimensions: Sequence[str]) -> pd.DataFrame:
    """Summarize technical attrition by condition, group, sex, or group x sex."""

    group_columns = list(dimensions) + ["qc_status"]
    summary = (
        qc.groupby(group_columns, dropna=False)
        .agg(
            rows=("subject_id", "size"),
            subjects=("subject_id", "nunique"),
            median_effective_clean_data_seconds=("effective_clean_data_seconds", "median"),
            median_rejected_epoch_fraction=("rejected_epoch_fraction", "median"),
        )
        .reset_index()
    )
    summary["notes"] = NOTICE
    return summary


def make_qc_summary_table(raw: pd.DataFrame, qc: pd.DataFrame, clean_audit: pd.DataFrame) -> pd.DataFrame:
    """Return compact Phase 4A QC summary metrics."""

    pass_rows = int((qc["qc_status"] == "pass").sum()) if "qc_status" in qc else 0
    invariant_passed = int((clean_audit["invariant_pass"] == True).sum()) if "invariant_pass" in clean_audit else 0
    values = pd.to_numeric(qc.get("effective_clean_data_seconds"), errors="coerce")
    rejected = pd.to_numeric(qc.get("rejected_epoch_fraction"), errors="coerce")
    return pd.DataFrame(
        [
            {
                "dataset": "ds007823",
                "raw_reading_rows": len(raw),
                "subject_condition_rows": len(qc),
                "qc_pass_rows": pass_rows,
                "clean_time_invariant_rows_passed": invariant_passed,
                "effective_clean_seconds_min": values.min(),
                "effective_clean_seconds_median": values.median(),
                "effective_clean_seconds_max": values.max(),
                "rejected_epoch_fraction_min": rejected.min(),
                "rejected_epoch_fraction_median": rejected.median(),
                "rejected_epoch_fraction_max": rejected.max(),
                "notes": "technical QC audit only, not biological inference",
            }
        ]
    )


def identify_problematic_subject_conditions(readiness: pd.DataFrame) -> pd.DataFrame:
    """Return rows needing exclusion, special handling, or human review."""

    if readiness.empty:
        return readiness.copy()
    problem = readiness[readiness["readiness_status"] != "ready_for_later_modeling_review"].copy()
    return problem.reset_index(drop=True)


def write_csv(frame: pd.DataFrame, path: str | Path) -> Path:
    """Write a CSV under the project root."""

    output = resolve_project_path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)
    return output


def phase4a_lock_validation_rows(
    config: Mapping[str, Any],
    lock: Mapping[str, Any],
    *,
    input_exists: Mapping[str, bool],
) -> pd.DataFrame:
    """Build the lock/environment validation table requested by Phase 4A."""

    permissions = lock.get("phase3b_permissions", {})
    approval = lock.get("approval", {})
    conditions = lock.get("condition_semantics", {})
    config_permissions = config.get("permissions", {})
    rows = [
        ("semantic_lock_file_exists", True, str(input_exists.get("semantic_lock", False)), "config/ds007823_semantic_lock.yaml"),
        ("semantic_lock_status_human_approved", lock.get("status") == "human_approved", str(lock.get("status")), "Required before Phase 4A review."),
        ("semantic_lock_current_hash", True, semantic_lock_hash(dict(lock)), "Current file hash is documented here."),
        ("group_mapping_approved", bool(approval.get("group_mapping_approved")), str(approval.get("group_mapping_approved")), "Group mapping is QC metadata only."),
        ("eyes_closed_mapping_approved", bool(conditions.get("eyes_closed", {}).get("approved")), str(conditions.get("eyes_closed", {}).get("approved")), "Exact label eyes_closed."),
        ("eyes_open_mapping_approved", bool(conditions.get("eyes_open", {}).get("approved")), str(conditions.get("eyes_open", {}).get("approved")), "Exact label eyes_open."),
        ("recovery_deferred", not bool(conditions.get("recovery", {}).get("approved")), str(conditions.get("recovery", {}).get("approved")), "Recovery remains deferred."),
        ("full_raw_download_permission_phase3b", bool(permissions.get("allow_full_ds007823_raw_download")), str(permissions.get("allow_full_ds007823_raw_download")), "Historical Phase 3B permission."),
        ("full_preprocessing_permission_phase3b", bool(permissions.get("allow_full_ds007823_preprocessing")), str(permissions.get("allow_full_ds007823_preprocessing")), "Historical Phase 3B permission."),
        ("feature_extraction_permission_phase3b", bool(permissions.get("allow_full_ds007823_feature_extraction")), str(permissions.get("allow_full_ds007823_feature_extraction")), "Historical Phase 3B permission."),
        ("inferential_statistics_permission_false", not bool(config_permissions.get("allow_inferential_statistics")) and not bool(permissions.get("allow_inferential_statistics")), f"config={config_permissions.get('allow_inferential_statistics')}; lock={permissions.get('allow_inferential_statistics')}", "Must remain false."),
        ("ds007605_permission_false_or_absent", not bool(config_permissions.get("allow_ds007605_processing")) and not bool(permissions.get("allow_ds007605_processing")), f"config={config_permissions.get('allow_ds007605_processing')}; lock={permissions.get('allow_ds007605_processing')}", "Must remain false or absent."),
        ("cross_dataset_permission_false_or_absent", not bool(config_permissions.get("allow_cross_dataset_analysis")) and not bool(permissions.get("allow_cross_dataset_convergence")), f"config={config_permissions.get('allow_cross_dataset_analysis')}; lock={permissions.get('allow_cross_dataset_convergence')}", "Must remain false or absent."),
    ]
    for input_name, exists in input_exists.items():
        rows.append((f"input_exists_{input_name}", bool(exists), str(exists), "Required Phase 4A input availability check."))
    return pd.DataFrame(
        [
            {
                "check_name": name,
                "status": "pass" if passed else "fail",
                "evidence": evidence,
                "notes": notes,
            }
            for name, passed, evidence, notes in rows
        ]
    )
