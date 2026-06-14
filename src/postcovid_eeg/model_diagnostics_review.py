"""Diagnostic review helpers for Phase 5B."""

# ruff: noqa: E501

from __future__ import annotations

from typing import Any

import pandas as pd


def flag_diagnostic_issues(diagnostics: pd.DataFrame, config: dict[str, Any]) -> pd.DataFrame:
    """Add pre-specified diagnostic flags to Phase 5A diagnostic rows."""

    flags = config["diagnostic_flags"]
    frame = diagnostics.copy()
    frame["flag_high_condition_number"] = frame["condition_number"].gt(float(flags["high_condition_number_threshold"]))
    frame["flag_high_standardized_residual"] = frame["max_abs_standardized_residual"].gt(float(flags["high_standardized_residual_threshold"]))
    frame["flag_high_cooks_distance"] = frame["max_cooks_distance"].gt(float(flags["high_cooks_distance_threshold"]))
    nobs = pd.to_numeric(frame.get("nobs", frame.get("n_total", pd.Series(index=frame.index, dtype=float))), errors="coerce")
    frame["cooks_4_over_n_threshold"] = 4 / nobs
    frame["flag_cooks_distance_4_over_n"] = frame["max_cooks_distance"].gt(frame["cooks_4_over_n_threshold"])
    primary = frame["condition"].astype(str).eq("eyes_closed")
    frame["flag_low_condition_n"] = (primary & frame["n_total"].lt(int(flags["min_condition_subjects_primary"]))) | (~primary & frame["n_total"].lt(int(flags["min_condition_subjects_secondary"])))
    frame["flag_low_group_n"] = (primary & (frame[["n_control", "n_covid"]].min(axis=1).lt(int(flags["min_group_subjects_primary"])))) | (~primary & (frame[["n_control", "n_covid"]].min(axis=1).lt(int(flags["min_group_subjects_secondary"]))))
    frame["flag_rank_or_collinearity_warning"] = frame.get("warnings", pd.Series("", index=frame.index)).fillna("").astype(str).str.contains("VIF|rank|collinear|condition", case=False, regex=True)
    flag_cols = [column for column in frame.columns if column.startswith("flag_")]
    frame["diagnostic_flag_count"] = frame[flag_cols].sum(axis=1)
    frame["diagnostic_status"] = frame.apply(classify_model_diagnostic_status, axis=1)
    return frame


def classify_model_diagnostic_status(row: pd.Series) -> str:
    """Classify one model row into a diagnostic review status."""

    if bool(row.get("flag_high_cooks_distance", False)) and bool(row.get("flag_high_standardized_residual", False)):
        return "do_not_interpret_without_review"
    if bool(row.get("flag_high_cooks_distance", False)) or (bool(row.get("flag_high_condition_number", False)) and bool(row.get("flag_high_standardized_residual", False))):
        return "major_flags"
    if bool(row.get("flag_high_condition_number", False)) or bool(row.get("flag_high_standardized_residual", False)) or bool(row.get("flag_cooks_distance_4_over_n", False)):
        return "moderate_flags"
    if bool(row.get("flag_low_condition_n", False)) or bool(row.get("flag_low_group_n", False)) or bool(row.get("flag_rank_or_collinearity_warning", False)):
        return "minor_flags"
    return "diagnostically_clean"


def summarize_diagnostic_flags(flagged: pd.DataFrame) -> pd.DataFrame:
    """Summarize diagnostic flags by condition and model tier."""

    flag_cols = [column for column in flagged.columns if column.startswith("flag_")]
    grouped = flagged.groupby(["condition", "condition_role", "model_tier"], dropna=False)
    rows = []
    for keys, frame in grouped:
        row = {"condition": keys[0], "condition_role": keys[1], "model_tier": keys[2], "models": len(frame)}
        for col in flag_cols:
            row[col] = int(frame[col].sum())
        for status, count in frame["diagnostic_status"].value_counts().items():
            row[f"status_{status}"] = int(count)
        rows.append(row)
    return pd.DataFrame(rows).fillna(0)
