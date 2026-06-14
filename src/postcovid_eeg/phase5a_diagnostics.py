"""Phase 5A diagnostic and sensitivity helper functions."""

# ruff: noqa: E501

from __future__ import annotations

import pandas as pd


def check_model_assumptions_summary(diagnostics: pd.DataFrame) -> pd.DataFrame:
    """Summarize model diagnostics without changing inclusion rules."""

    if diagnostics.empty:
        return pd.DataFrame(columns=["check_name", "status", "evidence", "notes"])
    completed = diagnostics[diagnostics["model_status"].eq("completed")] if "model_status" in diagnostics.columns else diagnostics
    rows = [
        {"check_name": "completed_models", "status": "pass" if len(completed) else "warn", "evidence": len(completed), "notes": "models with fitted OLS/HC3 results"},
        {"check_name": "skipped_or_failed_models", "status": "info", "evidence": len(diagnostics) - len(completed), "notes": "documented in model failures/skips"},
    ]
    if not completed.empty:
        rows.extend(
            [
                {"check_name": "high_condition_number", "status": "warn" if completed["condition_number"].gt(1000).any() else "pass", "evidence": int(completed["condition_number"].gt(1000).sum()), "notes": "condition number above conservative diagnostic threshold"},
                {"check_name": "large_standardized_residual", "status": "warn" if completed["max_abs_standardized_residual"].gt(3).any() else "pass", "evidence": int(completed["max_abs_standardized_residual"].gt(3).sum()), "notes": "models with max absolute standardized residual above 3"},
                {"check_name": "high_cooks_distance", "status": "warn" if completed["max_cooks_distance"].gt(1).any() else "pass", "evidence": int(completed["max_cooks_distance"].gt(1).sum()), "notes": "models with max Cooks distance above 1"},
            ]
        )
    return pd.DataFrame(rows)


def flag_influential_observations(diagnostics: pd.DataFrame) -> pd.DataFrame:
    """Flag model-level influence diagnostics; no rows are removed here."""

    if diagnostics.empty:
        return pd.DataFrame(columns=["flag", "count", "notes"])
    return pd.DataFrame(
        [
            {"flag": "max_abs_standardized_residual_gt_3", "count": int(diagnostics.get("max_abs_standardized_residual", pd.Series(dtype=float)).gt(3).sum()), "notes": "review before interpretation"},
            {"flag": "max_cooks_distance_gt_1", "count": int(diagnostics.get("max_cooks_distance", pd.Series(dtype=float)).gt(1).sum()), "notes": "review before interpretation"},
            {"flag": "condition_number_gt_1000", "count": int(diagnostics.get("condition_number", pd.Series(dtype=float)).gt(1000).sum()), "notes": "possible collinearity or scaling issue"},
        ]
    )


def summarize_residuals(diagnostics: pd.DataFrame) -> pd.DataFrame:
    """Return compact residual/diagnostic summaries by condition and tier."""

    if diagnostics.empty:
        return pd.DataFrame(columns=["condition", "model_tier", "condition_number", "max_abs_standardized_residual", "max_cooks_distance"])
    numeric = ["condition_number", "max_abs_standardized_residual", "max_cooks_distance", "r_squared"]
    existing = [column for column in numeric if column in diagnostics.columns]
    if not existing:
        return pd.DataFrame(columns=["condition", "model_tier", *numeric])
    return diagnostics.groupby(["condition", "model_tier"], dropna=False)[existing].median(numeric_only=True).reset_index()
