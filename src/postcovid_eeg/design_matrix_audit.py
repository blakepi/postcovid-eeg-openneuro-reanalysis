"""Predictor-only design matrix audits for Phase 4B."""

# ruff: noqa: E501

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from postcovid_eeg.config import resolve_project_path


def build_predictor_design_matrix(
    frame: pd.DataFrame,
    predictors: list[str],
) -> tuple[pd.DataFrame, list[str]]:
    """Build a predictor-only design matrix and never require feature outcomes."""

    used = [predictor for predictor in predictors if predictor in frame.columns]
    parts = [pd.DataFrame({"intercept": np.ones(len(frame), dtype=float)}, index=frame.index)]
    for predictor in used:
        series = frame[predictor]
        if predictor in {"group_harmonized", "sex"} or series.dtype == object:
            dummies = pd.get_dummies(series.astype("string"), prefix=predictor, drop_first=True, dummy_na=False, dtype=float)
            parts.append(dummies)
        else:
            parts.append(pd.DataFrame({predictor: pd.to_numeric(series, errors="coerce")}, index=frame.index))
    design = pd.concat(parts, axis=1).dropna(axis=0, how="any")
    return design, used


def check_design_matrix_rank(design: pd.DataFrame) -> dict[str, Any]:
    """Check design matrix rank without fitting any outcome model."""

    if design.empty:
        return {"n_rows": 0, "n_columns": int(design.shape[1]), "rank": 0, "full_rank": False}
    matrix = design.to_numpy(dtype=float)
    rank = int(np.linalg.matrix_rank(matrix))
    return {
        "n_rows": int(design.shape[0]),
        "n_columns": int(design.shape[1]),
        "rank": rank,
        "full_rank": bool(rank == design.shape[1]),
    }


def check_covariate_missingness(frame: pd.DataFrame, covariates: list[str]) -> pd.DataFrame:
    """Document covariate availability and missingness, including absent age."""

    rows = []
    for covariate in covariates:
        present = covariate in frame.columns
        missing = int(frame[covariate].isna().sum()) if present else len(frame)
        rows.append(
            {
                "covariate": covariate,
                "present": present,
                "rows": len(frame),
                "missing_rows": missing,
                "missing_fraction": missing / len(frame) if len(frame) else 0.0,
                "notes": "age unavailable in ds007823 metadata" if covariate == "age" and not present else "predictor/covariate availability audit only",
            }
        )
    return pd.DataFrame(rows)


def check_predictor_balance_counts(frame: pd.DataFrame) -> pd.DataFrame:
    """Return technical group/sex count balance checks only."""

    group_cols = [column for column in ["condition", "group_harmonized", "sex"] if column in frame.columns]
    if not group_cols:
        return pd.DataFrame(columns=["rows", "subjects", "notes"])
    counts = frame.drop_duplicates(["subject_id", "condition"]).groupby(group_cols, dropna=False).agg(rows=("subject_id", "size"), subjects=("subject_id", "nunique")).reset_index()
    counts["notes"] = "technical predictor balance counts only; not biological inference"
    return counts


def write_design_matrix_audit(
    frame: pd.DataFrame,
    model_tiers: dict[str, Any],
    output_path: str | Path,
) -> pd.DataFrame:
    """Write predictor-only design matrix rank audits for each condition and model tier."""

    rows = []
    subject_condition = frame.drop_duplicates(["subject_id", "condition"]).copy()
    for condition, condition_frame in subject_condition.groupby("condition", dropna=False):
        for tier_name, tier in model_tiers.items():
            predictors = list(tier.get("predictors", [])) + list(tier.get("optional_predictors", []))
            design, used = build_predictor_design_matrix(condition_frame, predictors)
            rank = check_design_matrix_rank(design)
            rows.append(
                {
                    "condition": condition,
                    "model_tier": tier_name,
                    "formula_template": tier.get("formula_template", ""),
                    "predictors_requested": ";".join(predictors),
                    "predictors_used": ";".join(used),
                    **rank,
                    "outcome_included": False,
                    "models_fit": False,
                    "p_values_computed": False,
                    "notes": "predictor-only design matrix audit; no outcome model fit",
                }
            )
    audit = pd.DataFrame(rows)
    output = resolve_project_path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    audit.to_csv(output, index=False)
    return audit
