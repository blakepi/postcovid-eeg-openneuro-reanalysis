"""Phase 5B review helpers for Phase 5A ds007823 outputs."""

# ruff: noqa: E501

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from postcovid_eeg.config import resolve_project_path

EXPECTED_RESULT_COLUMNS = {
    "dataset",
    "condition",
    "condition_role",
    "feature_family",
    "feature_name",
    "region",
    "model_tier",
    "outcome",
    "predictor",
    "contrast",
    "n_total",
    "n_control",
    "n_covid",
    "coef",
    "std_error",
    "ci_low",
    "ci_high",
    "p_value",
    "fdr_scope",
    "q_value",
    "hedges_g",
    "hedges_g_ci_low",
    "hedges_g_ci_high",
    "model_status",
    "skip_reason",
    "warnings",
}


class Phase5BValidationError(RuntimeError):
    """Raised when Phase 5A outputs are not valid inputs for Phase 5B."""


def _read_csv(path: str | Path) -> pd.DataFrame:
    return pd.read_csv(resolve_project_path(path))


def load_phase5a_outputs(config: dict[str, Any]) -> dict[str, pd.DataFrame]:
    """Load required Phase 5A output tables for Phase 5B review."""

    inputs = config["inputs"]
    outputs = {
        "results": _read_csv(inputs["phase5a_results"]),
        "diagnostics": _read_csv(inputs["phase5a_diagnostics"]),
    }
    dataset_path = inputs.get("phase5a_analysis_dataset")
    if dataset_path and resolve_project_path(dataset_path).exists():
        outputs["analysis_dataset"] = _read_csv(dataset_path)
    else:
        outputs["analysis_dataset"] = pd.DataFrame()
    return outputs


def validate_phase5a_outputs(results: pd.DataFrame, diagnostics: pd.DataFrame, analysis_dataset: pd.DataFrame | None = None) -> pd.DataFrame:
    """Validate Phase 5A outputs and return a row-level validation table."""

    rows: list[dict[str, Any]] = []

    def add(check_name: str, status: str, evidence: object, notes: str) -> None:
        rows.append({"check_name": check_name, "status": status, "evidence": str(evidence), "notes": notes})

    missing = sorted(EXPECTED_RESULT_COLUMNS - set(results.columns))
    add("required_result_columns", "pass" if not missing else "fail", missing, "Phase 5A result schema")
    add("result_rows_present", "pass" if len(results) else "fail", len(results), "Phase 5A result rows")
    add("diagnostic_rows_present", "pass" if len(diagnostics) else "fail", len(diagnostics), "Phase 5A diagnostic rows")
    add("ds007823_only", "pass" if set(results.get("dataset", pd.Series(dtype=str)).astype(str)) == {"ds007823"} else "fail", sorted(results.get("dataset", pd.Series(dtype=str)).astype(str).unique().tolist()), "no ds007605 rows")
    conditions = set(results.get("condition", pd.Series(dtype=str)).astype(str))
    add("approved_conditions_only", "pass" if conditions.issubset({"eyes_closed", "eyes_open"}) else "fail", sorted(conditions), "eyes-closed and eyes-open only")
    add("no_recovery_rows", "pass" if "recovery" not in conditions else "fail", int(results.get("condition", pd.Series(dtype=str)).astype(str).eq("recovery").sum()), "recovery remains deferred")
    proxy_count = int(results.get("feature_name", pd.Series(dtype=str)).astype(str).str.contains("aperiodic|proxy", case=False, regex=True).sum())
    add("no_aperiodic_proxy_rows", "pass" if proxy_count == 0 else "fail", proxy_count, "aperiodic proxy outputs not modeled")
    add("q_value_present", "pass" if "q_value" in results.columns else "fail", "q_value" in results.columns, "FDR column exists")
    role_map = dict(results[["condition", "condition_role"]].drop_duplicates().itertuples(index=False, name=None)) if {"condition", "condition_role"}.issubset(results.columns) else {}
    role_ok = role_map.get("eyes_closed") == "primary" and role_map.get("eyes_open") == "secondary_exploratory"
    add("condition_roles_preserved", "pass" if role_ok else "fail", role_map, "eyes-closed primary; eyes-open secondary/exploratory")
    if analysis_dataset is not None and not analysis_dataset.empty:
        add("analysis_dataset_available", "pass", len(analysis_dataset), "enables sensitivity reruns")
        add("analysis_dataset_ds007823_only", "pass" if set(analysis_dataset["dataset"].astype(str)) == {"ds007823"} else "fail", sorted(analysis_dataset["dataset"].astype(str).unique().tolist()), "no ds007605 analysis rows")
        add("analysis_dataset_no_recovery", "pass" if not analysis_dataset["condition"].astype(str).eq("recovery").any() else "fail", int(analysis_dataset["condition"].astype(str).eq("recovery").sum()), "no recovery sensitivity rows")
    else:
        add("analysis_dataset_available", "warn", 0, "sensitivity reruns that require rows will be partial")
    validation = pd.DataFrame(rows)
    if validation["status"].eq("fail").any():
        failures = validation.loc[validation["status"].eq("fail"), "check_name"].tolist()
        raise Phase5BValidationError("; ".join(failures))
    return validation


def summarize_phase5a_results(results: pd.DataFrame) -> pd.DataFrame:
    """Return top-level Phase 5A result counts."""

    return pd.DataFrame(
        [
            {"metric": "models_total", "value": len(results), "notes": "Phase 5A model rows"},
            {"metric": "models_completed", "value": int(results["model_status"].eq("completed").sum()), "notes": "completed OLS/HC3 rows"},
            {"metric": "models_skipped_or_failed", "value": int((~results["model_status"].eq("completed")).sum()), "notes": "documented skip/failure rows"},
            {"metric": "nominal_p_lt_0_05", "value": int(results["p_value"].lt(0.05).sum()), "notes": "review flags only"},
            {"metric": "fdr_q_lt_0_05", "value": int(results["q_value"].lt(0.05).sum()), "notes": "FDR-surviving outputs"},
        ]
    )


def summarize_by_condition(results: pd.DataFrame) -> pd.DataFrame:
    """Summarize Phase 5A outputs by condition."""

    frame = results.assign(nominal_p_lt_0_05=results["p_value"].lt(0.05), fdr_q_lt_0_05=results["q_value"].lt(0.05))
    return (
        frame.groupby(["condition", "condition_role"], dropna=False)
        .agg(models=("model_status", "size"), completed=("model_status", lambda x: int((x == "completed").sum())), nominal_p_lt_0_05=("nominal_p_lt_0_05", "sum"), fdr_q_lt_0_05=("fdr_q_lt_0_05", "sum"), median_abs_hedges_g=("hedges_g", lambda x: x.abs().median()))
        .reset_index()
    )


def summarize_by_feature_family(results: pd.DataFrame) -> pd.DataFrame:
    """Summarize Phase 5A outputs by condition, family, and tier."""

    frame = results.assign(nominal_p_lt_0_05=results["p_value"].lt(0.05), fdr_q_lt_0_05=results["q_value"].lt(0.05))
    return (
        frame.groupby(["condition", "condition_role", "feature_family", "model_tier"], dropna=False)
        .agg(models=("model_status", "size"), completed=("model_status", lambda x: int((x == "completed").sum())), nominal_p_lt_0_05=("nominal_p_lt_0_05", "sum"), fdr_q_lt_0_05=("fdr_q_lt_0_05", "sum"), median_abs_hedges_g=("hedges_g", lambda x: x.abs().median()))
        .reset_index()
    )


def summarize_nominal_and_fdr(results: pd.DataFrame) -> pd.DataFrame:
    """Summarize nominal and FDR outcomes without interpreting them as positive findings."""

    frame = results.assign(nominal_p_lt_0_05=results["p_value"].lt(0.05), fdr_q_lt_0_05=results["q_value"].lt(0.05))
    summary = (
        frame.groupby(["condition", "condition_role", "model_tier"], dropna=False)
        .agg(models=("model_status", "size"), nominal_p_lt_0_05=("nominal_p_lt_0_05", "sum"), fdr_q_lt_0_05=("fdr_q_lt_0_05", "sum"))
        .reset_index()
    )
    summary["interpretation_note"] = "Nominal-only rows are review flags, not positive findings."
    return summary
