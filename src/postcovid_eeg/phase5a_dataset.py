"""Phase 5A post-approval analysis-dataset construction."""

# ruff: noqa: E501

from __future__ import annotations

from typing import Any

import pandas as pd

READY_STATUS = "ready_for_later_modeling_review"


def _allowed_condition_roles(config: dict[str, Any]) -> dict[str, str]:
    allowed: dict[str, str] = {}
    for condition, spec in config.get("allowed_conditions", {}).items():
        if bool(spec.get("allow_models")):
            allowed[str(condition)] = str(spec.get("role", "unspecified"))
    if not allowed:
        scope = config.get("analysis_scope", {})
        primary = str(scope.get("primary_condition", "eyes_closed"))
        allowed[primary] = "primary"
    return allowed


def _contains_forbidden_pattern(value: object, patterns: list[str]) -> bool:
    text = str(value).lower()
    return any(str(pattern).lower() in text for pattern in patterns)


def classify_feature_scope(row: pd.Series, config: dict[str, Any]) -> tuple[str, str, bool]:
    """Return feature scope, role, and inclusion flag for one candidate row."""

    features = config.get("features", {})
    name = str(row.get("feature_name", ""))
    region = str(row.get("region", ""))
    family = str(row.get("feature_family", ""))
    for scope, rule in features.get("primary_rules", {}).items():
        if name in set(rule.get("feature_names", [])) and region in set(rule.get("regions", [])):
            return str(scope), "primary", True
    for scope, rule in features.get("secondary_rules", {}).items():
        if family in set(rule.get("feature_families", [])):
            return str(scope), "secondary_exploratory", True
    return "not_in_phase5a_scope", "excluded", False


def build_phase5a_analysis_dataset(candidate: pd.DataFrame, config: dict[str, Any]) -> pd.DataFrame:
    """Filter Phase 4B candidates to approved Phase 5A post-approval rows."""

    allowed_conditions = _allowed_condition_roles(config)
    features = config.get("features", {})
    include_statuses = set(features.get("include_statuses", ["computed"]))
    patterns = list(features.get("exclude_feature_name_patterns", []))
    frame = candidate.copy()
    frame = frame[frame["dataset"].astype(str).eq("ds007823")]
    frame = frame[frame["condition"].astype(str).isin(allowed_conditions)]
    frame = frame[frame["feature_status"].astype(str).isin(include_statuses)]
    if "subject_condition_readiness_status" in frame.columns:
        frame = frame[frame["subject_condition_readiness_status"].astype(str).eq(READY_STATUS)]
    if "feature_readiness_status" in frame.columns:
        frame = frame[frame["feature_readiness_status"].astype(str).eq(READY_STATUS)]
    frame = frame[frame["feature_value"].notna()]
    frame = frame[~frame["feature_family"].map(lambda value: _contains_forbidden_pattern(value, patterns))]
    frame = frame[~frame["feature_name"].map(lambda value: _contains_forbidden_pattern(value, patterns))]
    classified = frame.apply(lambda row: classify_feature_scope(row, config), axis=1, result_type="expand")
    classified.columns = ["feature_scope", "feature_role", "phase5a_include"]
    frame = pd.concat([frame.reset_index(drop=True), classified.reset_index(drop=True)], axis=1)
    frame = frame[frame["phase5a_include"]].copy()
    frame["condition_role"] = frame["condition"].map(allowed_conditions)
    frame["allowed_for_inference_now"] = True
    frame["modeling_approval_status"] = "human_modeling_approved"
    frame["outcome"] = "feature_value"
    frame["analysis_note"] = frame["condition"].map(
        {
            "eyes_closed": "primary condition; statistical output requires later interpretation",
            "eyes_open": "secondary/exploratory condition; lower readiness and attrition must be reported",
        }
    ).fillna("approved condition")
    sort_cols = ["condition", "subject_id", "feature_role", "feature_scope", "feature_family", "feature_name", "region"]
    return frame.sort_values(sort_cols).reset_index(drop=True)


def build_phase5a_wide_dataset(dataset: pd.DataFrame) -> pd.DataFrame:
    """Create one row per subject-condition with feature columns for audits/sensitivity."""

    index_cols = [
        "dataset",
        "subject_id",
        "condition",
        "condition_role",
        "group_original",
        "group_harmonized",
        "sex",
        "effective_clean_data_seconds",
        "condition_duration_sec",
        "rejected_epoch_fraction",
        "bad_channel_fraction",
        "n_eeg_channels",
    ]
    index_cols = [col for col in index_cols if col in dataset.columns]
    wide_source = dataset.copy()
    wide_source["feature_column"] = (
        wide_source["feature_family"].astype(str)
        + "__"
        + wide_source["feature_name"].astype(str)
        + "__"
        + wide_source["region"].astype(str)
    )
    wide = wide_source.pivot_table(index=index_cols, columns="feature_column", values="feature_value", aggfunc="first").reset_index()
    wide.columns = [str(col) for col in wide.columns]
    return wide


def audit_phase5a_analysis_dataset(dataset: pd.DataFrame, source: pd.DataFrame | None = None) -> pd.DataFrame:
    """Audit Phase 5A dataset construction with concise machine-readable rows."""

    rows: list[dict[str, Any]] = []

    def add(check_name: str, status: str, evidence: object, notes: str) -> None:
        rows.append({"check_name": check_name, "status": status, "evidence": str(evidence), "notes": notes})

    key = ["dataset", "subject_id", "condition", "region", "feature_family", "feature_name"]
    add("input_rows", "info", len(source) if source is not None else "not_recorded", "Phase 4B candidate rows inspected")
    add("output_rows", "pass" if len(dataset) else "fail", len(dataset), "Phase 5A approved long-format rows")
    add("ds007823_only", "pass" if set(dataset["dataset"].astype(str)) == {"ds007823"} else "fail", dataset["dataset"].unique().tolist(), "dataset boundary")
    add("conditions", "pass" if set(dataset["condition"].astype(str)).issubset({"eyes_closed", "eyes_open"}) else "fail", dataset["condition"].value_counts().to_dict(), "eyes-closed and eyes-open only")
    add("no_recovery", "pass" if not dataset["condition"].astype(str).eq("recovery").any() else "fail", int(dataset["condition"].astype(str).eq("recovery").sum()), "recovery remains deferred")
    add("no_aperiodic_proxy", "pass" if not dataset["feature_name"].astype(str).str.contains("aperiodic|proxy", case=False, regex=True).any() else "fail", int(dataset["feature_name"].astype(str).str.contains("aperiodic|proxy", case=False, regex=True).sum()), "proxy outputs excluded")
    add("no_duplicate_feature_rows", "pass" if not dataset.duplicated(key).any() else "fail", int(dataset.duplicated(key).sum()), "one feature per subject-condition-region")
    add("feature_values_present", "pass" if dataset["feature_value"].notna().all() else "fail", int(dataset["feature_value"].isna().sum()), "no missing outcomes")
    add("group_and_sex_present", "pass" if dataset[["group_harmonized", "sex"]].notna().all().all() else "fail", "group_harmonized;sex", "approved predictor/covariate present")
    for condition, frame in dataset.groupby("condition", dropna=False):
        add(f"subjects_{condition}", "pass", int(frame["subject_id"].nunique()), "unique modeled subjects for condition")
        add(f"group_subjects_{condition}", "pass", frame.groupby("group_harmonized")["subject_id"].nunique().to_dict(), "unique subjects by approved group")
        add(f"sex_subjects_{condition}", "pass", frame.groupby("sex")["subject_id"].nunique().to_dict(), "unique subjects by sex")
        if str(condition) == "eyes_open" and frame["subject_id"].nunique() < 60:
            add("eyes_open_sample_warning", "warn", int(frame["subject_id"].nunique()), "eyes-open is secondary/exploratory with lower retention")
    add("feature_rows_by_family_condition", "info", dataset.groupby(["condition", "feature_family"]).size().to_dict(), "feature row distribution")
    add("feature_combinations_by_condition", "info", dataset.groupby("condition")[["feature_family", "feature_name", "region"]].apply(lambda x: x.drop_duplicates().shape[0]).to_dict(), "unique feature-region combinations")
    for column in ["effective_clean_data_seconds", "rejected_epoch_fraction", "bad_channel_fraction", "n_eeg_channels"]:
        if column in dataset.columns:
            add(f"covariate_missing_{column}", "pass" if dataset[column].notna().all() else "fail", int(dataset[column].isna().sum()), "QC covariate missingness")
            add(f"covariate_distribution_{column}", "info", dataset.groupby("condition")[column].agg(["min", "max", "median"]).round(6).to_dict(), "QC covariate distribution by condition")
    if source is not None:
        add("excluded_rows", "info", len(source) - len(dataset), "input minus output after approved filters")
    return pd.DataFrame(rows)
