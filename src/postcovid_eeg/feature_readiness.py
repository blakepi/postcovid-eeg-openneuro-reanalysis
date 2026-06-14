"""Feature-readiness helpers for Phase 4A."""

# ruff: noqa: E501

from __future__ import annotations

from pathlib import Path

import pandas as pd

from postcovid_eeg.config import resolve_project_path
from postcovid_eeg.readiness import (
    FEATURE_PROXY_ONLY,
    FEATURE_READY,
    assign_feature_readiness_status,
)

REQUIRED_FEATURE_COLUMNS = [
    "dataset",
    "subject_id",
    "condition",
    "region",
    "feature_name",
    "feature_value",
    "feature_status",
    "n_epochs_used",
    "effective_clean_data_seconds",
]


def validate_feature_table_schema(feature_table: pd.DataFrame) -> None:
    """Fail clearly if the Phase 3B feature table lacks required columns."""

    missing = [column for column in REQUIRED_FEATURE_COLUMNS if column not in feature_table.columns]
    if missing:
        raise ValueError(f"feature table is missing required columns: {', '.join(missing)}")


def audit_feature_schema(feature_table: pd.DataFrame) -> pd.DataFrame:
    """Return a column-level schema audit table."""

    rows = []
    for column in REQUIRED_FEATURE_COLUMNS:
        rows.append(
            {
                "column": column,
                "status": "present" if column in feature_table.columns else "missing",
                "notes": "required Phase 4A feature-readiness column",
            }
        )
    for column in feature_table.columns:
        if column not in REQUIRED_FEATURE_COLUMNS:
            rows.append({"column": column, "status": "extra", "notes": "carried through for provenance"})
    return pd.DataFrame(rows)


def audit_feature_inventory(feature_table: pd.DataFrame) -> pd.DataFrame:
    """Summarize feature rows by condition, region, feature, family, and status."""

    validate_feature_table_schema(feature_table)
    inventory = (
        feature_table.groupby(["condition", "region", "feature_name", "feature_family", "feature_status"], dropna=False)
        .agg(
            rows=("feature_value", "size"),
            unique_subjects=("subject_id", "nunique"),
            computed_rows=("feature_status", lambda value: int((value == "computed").sum())),
            proxy_rows=("feature_status", lambda value: int((value == "aperiodic_readiness_only").sum())),
            missing_rows=("feature_value", lambda value: int(value.isna().sum())),
        )
        .reset_index()
    )
    inventory["notes"] = "feature-readiness summary only; no group-effect comparison"
    return inventory


def audit_feature_duplicates(feature_table: pd.DataFrame) -> pd.DataFrame:
    """Find duplicate feature rows using subject-condition-region-feature keys."""

    validate_feature_table_schema(feature_table)
    key = ["dataset", "subject_id", "condition", "region", "feature_name"]
    for optional in ("session", "run"):
        if optional in feature_table.columns:
            key.append(optional)
    duplicates = feature_table[feature_table.duplicated(key, keep=False)].copy()
    columns = key + ["duplicate_rows", "notes"]
    if duplicates.empty:
        return pd.DataFrame(columns=columns)
    result = duplicates.groupby(key, dropna=False).size().reset_index(name="duplicate_rows")
    result["notes"] = "duplicate feature rows require review; not removed silently"
    return result[columns]


def audit_feature_missingness(feature_table: pd.DataFrame) -> pd.DataFrame:
    """Summarize feature-value missingness without any group comparison."""

    validate_feature_table_schema(feature_table)
    temp = feature_table.copy()
    temp["feature_readiness_status"] = temp.apply(
        lambda row: assign_feature_readiness_status(
            feature_family=str(row.get("feature_family", "")),
            feature_status=str(row.get("feature_status", "")),
            missing_rows=int(pd.isna(row.get("feature_value"))),
        ),
        axis=1,
    )
    missing = (
        temp.groupby(["condition", "region", "feature_family", "feature_name", "feature_readiness_status"], dropna=False)
        .agg(
            rows=("feature_value", "size"),
            missing_feature_values=("feature_value", lambda value: int(value.isna().sum())),
            unique_subjects=("subject_id", "nunique"),
        )
        .reset_index()
    )
    missing["notes"] = "missingness audit only; no disease-effect analysis"
    return missing


def audit_feature_status(feature_table: pd.DataFrame) -> pd.DataFrame:
    """Summarize feature status counts."""

    validate_feature_table_schema(feature_table)
    status = (
        feature_table.groupby(["feature_family", "feature_status"], dropna=False)
        .agg(rows=("feature_value", "size"), unique_subjects=("subject_id", "nunique"))
        .reset_index()
    )
    status["notes"] = "aperiodic proxy rows are readiness-only"
    return status


def make_feature_readiness_table(feature_table: pd.DataFrame) -> pd.DataFrame:
    """Classify each feature as ready, proxy-only, needs-review, or not-ready."""

    validate_feature_table_schema(feature_table)
    grouped = (
        feature_table.groupby(["condition", "region", "feature_family", "feature_name"], dropna=False)
        .agg(
            rows=("feature_value", "size"),
            unique_subjects=("subject_id", "nunique"),
            statuses=("feature_status", lambda value: ";".join(sorted(value.astype(str).unique()))),
            missing_rows=("feature_value", lambda value: int(value.isna().sum())),
        )
        .reset_index()
    )
    grouped["feature_readiness_status"] = grouped.apply(
        lambda row: assign_feature_readiness_status(
            feature_family=str(row["feature_family"]),
            feature_status=str(row["statuses"]),
            missing_rows=int(row["missing_rows"]),
        ),
        axis=1,
    )
    grouped["allowed_for_inference_now"] = False
    grouped["notes"] = grouped["feature_readiness_status"].map(
        {
            FEATURE_READY: "candidate for later human modeling review only",
            FEATURE_PROXY_ONLY: "aperiodic proxy only; do not model yet",
        }
    ).fillna("needs human review before any modeling")
    return grouped


def make_analytic_readiness_table(
    feature_table: pd.DataFrame,
    subject_condition_readiness: pd.DataFrame,
) -> pd.DataFrame:
    """Merge feature availability with subject-condition technical readiness."""

    validate_feature_table_schema(feature_table)
    readiness_cols = ["dataset", "subject_id", "condition", "readiness_status", "readiness_reason"]
    readiness = subject_condition_readiness[[column for column in readiness_cols if column in subject_condition_readiness]].rename(
        columns={
            "readiness_status": "subject_condition_readiness_status",
            "readiness_reason": "subject_condition_readiness_reason",
        }
    )
    table = feature_table.merge(readiness, on=["dataset", "subject_id", "condition"], how="left")
    table["feature_readiness_status"] = table.apply(
        lambda row: assign_feature_readiness_status(
            feature_family=str(row.get("feature_family", "")),
            feature_status=str(row.get("feature_status", "")),
            missing_rows=int(pd.isna(row.get("feature_value"))),
        ),
        axis=1,
    )
    table["feature_value_present"] = table["feature_value"].notna()
    table["allowed_for_inference_now"] = False
    table["candidate_for_later_modeling_review"] = (
        table["subject_condition_readiness_status"].eq("ready_for_later_modeling_review")
        & table["feature_readiness_status"].eq("ready_for_later_modeling_review")
        & table["feature_value_present"]
    )
    table["notes"] = "technical readiness only; modeling remains locked pending human approval"
    columns = [
        "dataset",
        "subject_id",
        "group_original",
        "group_harmonized",
        "sex",
        "condition",
        "region",
        "feature_family",
        "feature_name",
        "feature_status",
        "feature_readiness_status",
        "feature_value_present",
        "n_epochs_used",
        "effective_clean_data_seconds",
        "condition_duration_sec",
        "subject_condition_readiness_status",
        "subject_condition_readiness_reason",
        "allowed_for_inference_now",
        "candidate_for_later_modeling_review",
        "notes",
    ]
    return table[[column for column in columns if column in table.columns]].copy()


def identify_feature_family_coverage(feature_table: pd.DataFrame) -> pd.DataFrame:
    """Summarize feature-family and region coverage."""

    validate_feature_table_schema(feature_table)
    coverage = (
        feature_table.groupby(["feature_family", "region"], dropna=False)
        .agg(rows=("feature_value", "size"), unique_subjects=("subject_id", "nunique"))
        .reset_index()
    )
    coverage["notes"] = "coverage audit only"
    return coverage


def write_csv(frame: pd.DataFrame, path: str | Path) -> Path:
    """Write a CSV under the project root."""

    output = resolve_project_path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)
    return output


def summarize_feature_availability(candidate_table: pd.DataFrame) -> pd.DataFrame:
    """Summarize model-candidate feature availability without group-value aggregation."""

    group_cols = ["condition", "region", "feature_family", "feature_name"]
    summary = (
        candidate_table.groupby(group_cols, dropna=False)
        .agg(
            rows=("subject_id", "size"),
            subjects=("subject_id", "nunique"),
            feature_value_present=("feature_value", lambda value: int(value.notna().sum())),
        )
        .reset_index()
    )
    summary["notes"] = "availability audit only; no group feature-value summaries"
    return summary


def summarize_feature_missingness(candidate_table: pd.DataFrame) -> pd.DataFrame:
    """Summarize candidate feature missingness without inference."""

    group_cols = ["condition", "region", "feature_family", "feature_name"]
    summary = (
        candidate_table.groupby(group_cols, dropna=False)
        .agg(rows=("subject_id", "size"), missing_values=("feature_value", lambda value: int(value.isna().sum())))
        .reset_index()
    )
    summary["missing_fraction"] = summary["missing_values"] / summary["rows"].where(summary["rows"] != 0, 1)
    summary["notes"] = "missingness audit only; no p-values or group differences"
    return summary


def summarize_feature_ranges_pooled(candidate_table: pd.DataFrame) -> pd.DataFrame:
    """Summarize pooled numeric ranges without grouping by disease status."""

    rows = []
    for keys, frame in candidate_table.groupby(["condition", "region", "feature_family", "feature_name"], dropna=False):
        values = pd.to_numeric(frame["feature_value"], errors="coerce").dropna()
        rows.append(
            {
                "condition": keys[0],
                "region": keys[1],
                "feature_family": keys[2],
                "feature_name": keys[3],
                "rows": len(frame),
                "nonmissing_values": len(values),
                "pooled_min": values.min() if len(values) else pd.NA,
                "pooled_median": values.median() if len(values) else pd.NA,
                "pooled_max": values.max() if len(values) else pd.NA,
                "notes": "pooled feature range only; not group stratified",
            }
        )
    return pd.DataFrame(rows)


def flag_pooled_feature_outliers(candidate_table: pd.DataFrame, *, iqr_multiplier: float = 3.0) -> pd.DataFrame:
    """Flag pooled robust outliers without using group labels."""

    rows = []
    for keys, frame in candidate_table.groupby(["condition", "region", "feature_family", "feature_name"], dropna=False):
        values = pd.to_numeric(frame["feature_value"], errors="coerce")
        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - iqr_multiplier * iqr
        upper = q3 + iqr_multiplier * iqr
        outliers = values.lt(lower) | values.gt(upper)
        rows.append(
            {
                "condition": keys[0],
                "region": keys[1],
                "feature_family": keys[2],
                "feature_name": keys[3],
                "rows": len(frame),
                "pooled_outlier_rows": int(outliers.fillna(False).sum()),
                "pooled_outlier_rule": f"outside Q1/Q3 +/- {iqr_multiplier}*IQR",
                "notes": "pooled robust outlier flag only; no group comparison",
            }
        )
    return pd.DataFrame(rows)


def classify_feature_family_readiness(candidate_table: pd.DataFrame) -> pd.DataFrame:
    """Classify Phase 5 feature readiness using condition, feature, and region policy only."""

    primary_rules = [
        ({"relative_theta_power", "log_theta_power"}, {"frontal", "central"}),
        ({"slowing_index"}, {"global", "frontal", "central"}),
        ({"relative_alpha_power", "log_alpha_power"}, {"posterior", "occipital", "parietal"}),
        ({"individual_alpha_frequency"}, {"posterior", "occipital", "parietal", "global"}),
    ]
    availability = summarize_feature_availability(candidate_table)
    statuses = []
    for _, row in availability.iterrows():
        name = str(row["feature_name"])
        region = str(row["region"])
        condition = str(row["condition"])
        if any(name in names and region in regions for names, regions in primary_rules):
            status = "phase5_primary_candidate" if condition == "eyes_closed" else "phase5_secondary_candidate"
        elif condition == "eyes_open":
            status = "phase5_secondary_candidate"
        else:
            status = "phase5_secondary_candidate"
        statuses.append(status)
    availability["phase5_feature_readiness_status"] = statuses
    availability["notes"] = "classification uses QC/readiness and a priori feature policy only"
    return availability
