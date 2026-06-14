"""Amplitude-threshold sensitivity for ds007823 Phase 3A."""

from __future__ import annotations

from typing import Any

import pandas as pd


def summarize_threshold_sensitivity(qc_rows: list[dict[str, Any]]) -> pd.DataFrame:
    """Summarize retained data by threshold and condition."""

    frame = pd.DataFrame(qc_rows)
    if frame.empty:
        return pd.DataFrame()
    return (
        frame.groupby(["amplitude_rejection_uv", "condition"], dropna=False)
        .agg(
            n_subjects=("subject_id", "nunique"),
            median_clean_seconds=("clean_data_seconds", "median"),
            min_clean_seconds=("clean_data_seconds", "min"),
            median_rejected_fraction=("rejected_epoch_fraction", "median"),
            pass_count=("qc_status", lambda value: int((value == "pass").sum())),
        )
        .reset_index()
    )


def recommend_primary_threshold_without_group_effects(
    sensitivity: pd.DataFrame,
    configured_primary: float = 150,
) -> dict[str, str | float]:
    """Recommend a threshold using technical retention only."""

    if sensitivity.empty:
        return {
            "recommended_threshold_uv": configured_primary,
            "recommendation": "needs_more_pilot",
            "rationale": "No threshold sensitivity rows were available.",
        }
    primary = sensitivity[sensitivity["amplitude_rejection_uv"] == configured_primary]
    if not primary.empty and (primary["pass_count"] > 0).all():
        return {
            "recommended_threshold_uv": configured_primary,
            "recommendation": "keep_configured_primary",
            "rationale": (
                "Configured primary threshold retained passing data for supported conditions."
            ),
        }
    candidates = sensitivity.sort_values(
        ["pass_count", "median_clean_seconds"], ascending=[False, False]
    )
    threshold = float(candidates["amplitude_rejection_uv"].iloc[0])
    return {
        "recommended_threshold_uv": threshold,
        "recommendation": "consider_protocol_update",
        "rationale": "Technical retention favored this threshold; no group effects were used.",
    }
