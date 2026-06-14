"""Analysis-set freezing utilities for Phase 4B."""

# ruff: noqa: E501

from __future__ import annotations

import hashlib
from typing import Any

import pandas as pd

from postcovid_eeg.config import resolve_project_path
from postcovid_eeg.modeling_lock import compute_file_hash

KEY_COLUMNS = ["dataset", "subject_id", "condition", "region", "feature_family", "feature_name"]


def validate_required_columns(frame: pd.DataFrame, required: list[str], table_name: str) -> None:
    missing = [column for column in required if column not in frame.columns]
    if missing:
        raise ValueError(f"{table_name} missing required columns: {', '.join(missing)}")


def load_phase4a_tables(config: dict[str, Any]) -> dict[str, pd.DataFrame]:
    inputs = config.get("inputs", {})
    return {
        "subject_readiness": pd.read_csv(resolve_project_path(inputs["phase4a_subject_condition_readiness"])),
        "analytic_readiness": pd.read_csv(resolve_project_path(inputs["phase4a_analytic_readiness"])),
        "feature_table": pd.read_csv(resolve_project_path(inputs["phase3b_feature_table"])),
        "preprocessing_qc": pd.read_csv(resolve_project_path(inputs["phase3b_preprocessing_qc"])),
    }


def _analysis_row_id(row: pd.Series) -> str:
    payload = "|".join(str(row.get(column, "")) for column in KEY_COLUMNS)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def merge_feature_and_qc_tables(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    analytic = tables["analytic_readiness"].copy()
    features = tables["feature_table"].copy()
    qc = tables["preprocessing_qc"].copy()
    validate_required_columns(analytic, KEY_COLUMNS + ["candidate_for_later_modeling_review"], "analytic readiness")
    validate_required_columns(features, KEY_COLUMNS + ["feature_value"], "Phase 3B feature table")
    validate_required_columns(qc, ["dataset", "subject_id", "condition"], "Phase 3B preprocessing QC")
    feature_cols = KEY_COLUMNS + [column for column in ["feature_value", "feature_unit", "freq_low_hz", "freq_high_hz"] if column in features]
    merged = analytic.merge(features[feature_cols], on=KEY_COLUMNS, how="left", validate="one_to_one")
    qc_cols = [
        "dataset",
        "subject_id",
        "condition",
        "rejected_epoch_fraction",
        "bad_channel_fraction",
        "n_eeg_channels",
        "n_epochs_total",
        "n_epochs_retained",
    ]
    merged = merged.merge(qc[[column for column in qc_cols if column in qc]], on=["dataset", "subject_id", "condition"], how="left")
    return merged


def filter_model_candidate_rows(merged: pd.DataFrame) -> pd.DataFrame:
    candidate = merged.copy()
    mask = (
        candidate["dataset"].eq("ds007823")
        & candidate["condition"].isin(["eyes_closed", "eyes_open"])
        & candidate["candidate_for_later_modeling_review"].astype(bool)
        & candidate["feature_readiness_status"].eq("ready_for_later_modeling_review")
        & candidate["feature_status"].eq("computed")
        & candidate["feature_value"].notna()
    )
    candidate = candidate[mask].copy()
    candidate["phase4b_candidate_status"] = candidate["condition"].map(
        {"eyes_closed": "primary_candidate", "eyes_open": "secondary_candidate"}
    )
    return candidate


def freeze_analysis_table(
    frame: pd.DataFrame,
    *,
    semantic_lock_hash: str,
    modeling_lock_hash: str,
    input_hashes: dict[str, str],
) -> pd.DataFrame:
    frozen = frame.copy()
    frozen["semantic_lock_hash"] = semantic_lock_hash
    frozen["modeling_lock_hash"] = modeling_lock_hash
    for name, value in input_hashes.items():
        frozen[f"input_hash_{name}"] = value
    frozen["allowed_for_inference_now"] = False
    frozen["phase5_requires_human_approval"] = True
    frozen["analysis_set_id"] = frozen.apply(_analysis_row_id, axis=1)
    sort_cols = [column for column in KEY_COLUMNS if column in frozen.columns]
    return frozen.sort_values(sort_cols).reset_index(drop=True)


def build_phase4b_analysis_sets(
    config: dict[str, Any],
    *,
    semantic_lock_hash: str,
    modeling_lock_hash: str,
) -> dict[str, pd.DataFrame]:
    tables = load_phase4a_tables(config)
    merged = merge_feature_and_qc_tables(tables)
    inputs = config.get("inputs", {})
    input_hashes = {
        "phase4a_analytic": compute_file_hash(inputs["phase4a_analytic_readiness"]),
        "phase4a_subject_readiness": compute_file_hash(inputs["phase4a_subject_condition_readiness"]),
        "phase3b_feature_table": compute_file_hash(inputs["phase3b_feature_table"]),
    }
    candidate = freeze_analysis_table(
        filter_model_candidate_rows(merged),
        semantic_lock_hash=semantic_lock_hash,
        modeling_lock_hash=modeling_lock_hash,
        input_hashes=input_hashes,
    )
    primary = candidate[candidate["condition"] == "eyes_closed"].copy().reset_index(drop=True)
    secondary = candidate[candidate["condition"] == "eyes_open"].copy().reset_index(drop=True)
    proxy = merged[merged["feature_readiness_status"].eq("proxy_only_do_not_model_yet")].copy()
    proxy["defer_reason"] = "aperiodic proxy is readiness-only and not final specparam output"
    excluded = tables["subject_readiness"][tables["subject_readiness"]["readiness_status"] != "ready_for_later_modeling_review"].copy()
    excluded["defer_reason"] = excluded["readiness_reason"]
    return {
        "candidate_long": candidate,
        "primary_eyes_closed": primary,
        "secondary_eyes_open": secondary,
        "aperiodic_proxy_deferred": proxy.reset_index(drop=True),
        "deferred_or_excluded": excluded.reset_index(drop=True),
    }


def write_analysis_set_manifest(tables: dict[str, pd.DataFrame], paths: dict[str, str]) -> pd.DataFrame:
    rows = []
    for name, frame in tables.items():
        path = paths[name]
        output = resolve_project_path(path)
        output.parent.mkdir(parents=True, exist_ok=True)
        frame.to_csv(output, index=False)
        rows.append(
            {
                "table_name": name,
                "path": path,
                "rows": len(frame),
                "subjects": int(frame["subject_id"].nunique()) if "subject_id" in frame else 0,
                "conditions": ";".join(sorted(frame["condition"].dropna().astype(str).unique())) if "condition" in frame else "",
                "file_hash": compute_file_hash(path),
                "notes": "Phase 4B frozen candidate/deferred table; no inference run.",
            }
        )
    manifest = pd.DataFrame(rows).sort_values("table_name").reset_index(drop=True)
    return manifest
