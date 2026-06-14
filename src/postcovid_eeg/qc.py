"""Quality-control planning helpers for mock Phase 0 tables."""

from __future__ import annotations

import pandas as pd


def required_qc_columns() -> list[str]:
    """Return planned QC columns required before later model tiers."""

    return [
        "dataset",
        "subject_id",
        "clean_data_seconds",
        "bad_channel_fraction",
        "rejected_epoch_fraction",
    ]


def validate_qc_table(df: pd.DataFrame) -> pd.DataFrame:
    """Return a column-availability audit for a QC table."""

    rows = []
    for column in required_qc_columns():
        rows.append(
            {
                "column": column,
                "present": column in df.columns,
                "n_missing": int(df[column].isna().sum()) if column in df.columns else None,
                "severity": "required_for_qc_adjusted_models",
            }
        )
    return pd.DataFrame(rows)


def apply_planned_qc_thresholds(df: pd.DataFrame, thresholds: dict) -> pd.DataFrame:
    """Apply planned QC thresholds to a mock/example QC table."""

    output = df.copy()
    output["qc_pass_min_clean_data_primary"] = output["clean_data_seconds"] >= thresholds.get(
        "min_clean_data_sec_primary", 120
    )
    output["qc_pass_bad_channel_fraction"] = output["bad_channel_fraction"] <= thresholds.get(
        "max_bad_channel_fraction", 0.30
    )
    output["qc_pass_rejected_epoch_fraction"] = output["rejected_epoch_fraction"] <= thresholds.get(
        "max_rejected_epoch_fraction", 0.50
    )
    output["qc_pass_primary"] = output[
        [
            "qc_pass_min_clean_data_primary",
            "qc_pass_bad_channel_fraction",
            "qc_pass_rejected_epoch_fraction",
        ]
    ].all(axis=1)
    return output


def exclusion_audit_template() -> pd.DataFrame:
    """Return an empty exclusion audit table for later phases."""

    return pd.DataFrame(
        columns=[
            "dataset",
            "subject_id",
            "stage",
            "reason",
            "severity",
            "config_path",
            "review_status",
        ]
    )


def flag_high_missingness(missingness: pd.DataFrame, *, threshold_pct: float) -> pd.DataFrame:
    """Flag columns whose missingness exceeds a planned threshold."""

    if "pct_missing" not in missingness.columns:
        raise ValueError("missingness table must include pct_missing.")
    flagged = missingness.copy()
    flagged["above_threshold"] = flagged["pct_missing"] > threshold_pct
    return flagged
