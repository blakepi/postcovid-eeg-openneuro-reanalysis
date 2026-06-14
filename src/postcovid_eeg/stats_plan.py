"""Statistics-plan validation helpers."""

from __future__ import annotations

import pandas as pd


def required_model_columns(model_config: dict, model_name: str) -> list[str]:
    """Return covariates required by a configured model tier."""

    tiers = model_config.get("model_tiers", {})
    if model_name not in tiers:
        raise KeyError(f"Unknown model tier: {model_name}")
    return list(tiers[model_name].get("covariates", []))


def check_model_columns_available(df: pd.DataFrame, required_columns: list[str]) -> pd.DataFrame:
    """Audit whether planned model columns exist in a DataFrame."""

    rows = []
    for column in required_columns:
        rows.append(
            {
                "column": column,
                "present": column in df.columns,
                "n_missing": int(df[column].isna().sum()) if column in df.columns else None,
            }
        )
    return pd.DataFrame(rows)


def make_model_formula(outcome: str, predictor: str, covariates: list[str]) -> str:
    """Create a statsmodels-compatible formula string without fitting a model."""

    terms = [predictor, *covariates]
    return f"{outcome} ~ " + " + ".join(terms)


def validate_stats_plan(config: dict) -> None:
    """Validate conservative Phase 0 analysis-plan settings."""

    styles = set(config.get("primary_inference_style", []))
    if "avoid_raw_pooling_as_primary_analysis" not in styles:
        raise ValueError("The main analysis plan must avoid raw pooling as the primary analysis.")
    if config.get("phase_0_boundary", {}).get("run_real_models_in_phase_0") is not False:
        raise ValueError("Phase 0 must not run real statistical models.")
