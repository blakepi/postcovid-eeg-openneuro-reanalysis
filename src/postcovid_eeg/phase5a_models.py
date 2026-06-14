"""Approved Phase 5A statistical modeling helpers."""

# ruff: noqa: E501

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf


def _bh_fdr(p_values: pd.Series) -> pd.Series:
    p = pd.to_numeric(p_values, errors="coerce")
    out = pd.Series(np.nan, index=p.index, dtype=float)
    valid = p.dropna().sort_values()
    if valid.empty:
        return out
    n = len(valid)
    adjusted = valid * n / np.arange(1, n + 1)
    adjusted = adjusted.iloc[::-1].cummin().iloc[::-1].clip(upper=1.0)
    out.loc[adjusted.index] = adjusted
    return out


def model_tiers_from_config(config: dict[str, Any]) -> dict[str, list[str]]:
    """Return model tier to covariate list mapping."""

    tiers = config.get("models", {}).get("tiers", config.get("model_tiers", {}))
    parsed: dict[str, list[str]] = {}
    for tier, spec in tiers.items():
        if isinstance(spec, dict):
            parsed[str(tier)] = [str(value) for value in spec.get("covariates", [])]
        else:
            parsed[str(tier)] = []
    if not parsed:
        parsed = {"model_1_unadjusted_group": [], "model_2_sex_adjusted": ["sex"]}
    return parsed


def _minimums(config: dict[str, Any], condition: str) -> tuple[int, int]:
    models = config.get("models", {})
    min_group = int(models.get("minimum_n_per_group", {}).get(condition, 3))
    min_total = int(models.get("minimum_total_n", {}).get(condition, min_group * 2))
    return min_group, min_total


def _design_matrix(frame: pd.DataFrame, covariates: list[str]) -> pd.DataFrame:
    design = pd.DataFrame(index=frame.index)
    design["Intercept"] = 1.0
    design["group_covid"] = (frame["group_harmonized"].astype(str) == "covid").astype(float)
    if "sex" in covariates:
        design["sex_M"] = (frame["sex"].astype(str) == "M").astype(float)
    for covariate in covariates:
        if covariate == "sex":
            continue
        design[covariate] = pd.to_numeric(frame[covariate], errors="coerce")
    return design


def _max_vif(design: pd.DataFrame) -> float:
    predictors = [column for column in design.columns if column != "Intercept"]
    if len(predictors) < 2:
        return float("nan")
    values = design.astype(float)
    vifs: list[float] = []
    for target in predictors:
        y = values[target].to_numpy(dtype=float)
        others = [column for column in values.columns if column not in {target}]
        x = values[others].to_numpy(dtype=float)
        try:
            beta, *_ = np.linalg.lstsq(x, y, rcond=None)
            pred = x @ beta
            ss_res = float(np.sum((y - pred) ** 2))
            ss_tot = float(np.sum((y - y.mean()) ** 2))
            if ss_tot <= 0:
                vifs.append(float("inf"))
            else:
                r2 = max(0.0, min(1.0, 1.0 - ss_res / ss_tot))
                vifs.append(float("inf") if r2 >= 0.999999 else 1.0 / (1.0 - r2))
        except np.linalg.LinAlgError:
            vifs.append(float("inf"))
    return float(np.nanmax(vifs)) if vifs else float("nan")


def compute_group_effect_sizes(frame: pd.DataFrame) -> dict[str, float]:
    """Compute descriptive Hedges g for the approved group contrast."""

    control = pd.to_numeric(frame.loc[frame["group_harmonized"] == "control", "feature_value"], errors="coerce").dropna()
    covid = pd.to_numeric(frame.loc[frame["group_harmonized"] == "covid", "feature_value"], errors="coerce").dropna()
    if len(control) < 2 or len(covid) < 2:
        return {"hedges_g": np.nan, "hedges_g_ci_low": np.nan, "hedges_g_ci_high": np.nan, "mean_control": control.mean(), "mean_covid": covid.mean(), "sd_pooled": np.nan}
    sd_pooled = np.sqrt(((len(control) - 1) * control.var(ddof=1) + (len(covid) - 1) * covid.var(ddof=1)) / (len(control) + len(covid) - 2))
    d = (covid.mean() - control.mean()) / sd_pooled if sd_pooled else np.nan
    correction = 1 - (3 / (4 * (len(control) + len(covid)) - 9))
    g = d * correction
    var_d = (len(control) + len(covid)) / (len(control) * len(covid)) + (g**2 / (2 * (len(control) + len(covid) - 2)))
    se_g = np.sqrt(var_d) if pd.notna(var_d) else np.nan
    return {"hedges_g": g, "hedges_g_ci_low": g - 1.96 * se_g, "hedges_g_ci_high": g + 1.96 * se_g, "mean_control": control.mean(), "mean_covid": covid.mean(), "sd_pooled": sd_pooled}


def _formula(covariates: list[str]) -> str:
    terms = ['C(group_harmonized, Treatment(reference="control"))']
    if "sex" in covariates:
        terms.append('C(sex, Treatment(reference="F"))')
    terms.extend(covariate for covariate in covariates if covariate != "sex")
    return "feature_value ~ " + " + ".join(terms)


def audit_planned_models(dataset: pd.DataFrame, config: dict[str, Any]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Audit every condition-feature-region-tier design before model fitting."""

    audit_rows: list[dict[str, Any]] = []
    plan_rows: list[dict[str, Any]] = []
    skip_rows: list[dict[str, Any]] = []
    tiers = model_tiers_from_config(config)
    group_cols = ["condition", "condition_role", "feature_scope", "feature_role", "feature_family", "feature_name", "region"]
    for keys, frame in dataset.groupby(group_cols, dropna=False):
        condition = str(keys[0])
        min_group, min_total = _minimums(config, condition)
        n_total = int(frame["subject_id"].nunique())
        n_control = int(frame.loc[frame["group_harmonized"] == "control", "subject_id"].nunique())
        n_covid = int(frame.loc[frame["group_harmonized"] == "covid", "subject_id"].nunique())
        for tier, covariates in tiers.items():
            skip_reason = ""
            warnings: list[str] = []
            missing_covariates = [covariate for covariate in covariates if covariate not in frame.columns]
            if n_total < min_total:
                skip_reason = f"total N below minimum for {condition}: {n_total} < {min_total}"
            elif n_control < min_group or n_covid < min_group:
                skip_reason = f"group N below minimum for {condition}: control={n_control}, covid={n_covid}, minimum={min_group}"
            elif missing_covariates:
                skip_reason = "missing covariates: " + ";".join(missing_covariates)
            elif frame[["feature_value", "group_harmonized", *covariates]].isna().any().any():
                skip_reason = "missing outcome, predictor, or covariate values"
            design = _design_matrix(frame, covariates) if not missing_covariates else pd.DataFrame()
            rank = int(np.linalg.matrix_rank(design.to_numpy(dtype=float))) if not design.empty else 0
            n_columns = int(design.shape[1]) if not design.empty else 0
            full_rank = bool(rank == n_columns and n_columns > 0)
            near_zero = []
            if not design.empty:
                for column in design.columns:
                    if column != "Intercept" and design[column].nunique(dropna=True) < 2:
                        near_zero.append(column)
            if not skip_reason and near_zero:
                skip_reason = "near-zero variance predictors: " + ";".join(near_zero)
            if not skip_reason and not full_rank:
                skip_reason = "rank-deficient design matrix"
            max_vif = _max_vif(design) if not design.empty and full_rank else float("nan")
            if pd.notna(max_vif) and max_vif > 10:
                warnings.append(f"high max VIF={max_vif:.2f}")
            status = "planned" if not skip_reason else "skipped"
            base = {
                "dataset": "ds007823",
                "condition": keys[0],
                "condition_role": keys[1],
                "feature_scope": keys[2],
                "feature_role": keys[3],
                "feature_family": keys[4],
                "feature_name": keys[5],
                "region": keys[6],
                "model_tier": tier,
                "outcome": "feature_value",
                "predictor": "group_harmonized",
                "contrast": "covid_vs_control",
                "covariates": ";".join(covariates),
                "n_total": n_total,
                "n_control": n_control,
                "n_covid": n_covid,
                "minimum_total_n": min_total,
                "minimum_n_per_group": min_group,
                "n_columns": n_columns,
                "rank": rank,
                "full_rank": full_rank,
                "max_vif": max_vif,
                "model_status": status,
                "skip_reason": skip_reason,
                "warnings": "; ".join(warnings),
                "formula": _formula(covariates),
            }
            audit_rows.append(base)
            plan_rows.append(base)
            if skip_reason:
                skip_rows.append(base)
    return pd.DataFrame(audit_rows), pd.DataFrame(plan_rows), pd.DataFrame(skip_rows)


def fit_approved_ols_hc3_models(dataset: pd.DataFrame, config: dict[str, Any], model_plan: pd.DataFrame | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Fit approved OLS HC3 models and return result and diagnostic tables."""

    if model_plan is None:
        _, model_plan, _ = audit_planned_models(dataset, config)
    rows: list[dict[str, Any]] = []
    diagnostics: list[dict[str, Any]] = []
    key_cols = ["condition", "feature_family", "feature_name", "region"]
    for _, plan in model_plan.iterrows():
        mask = pd.Series(True, index=dataset.index)
        for column in key_cols:
            mask &= dataset[column].astype(str).eq(str(plan[column]))
        frame = dataset[mask].copy()
        common = {column: plan.get(column) for column in ["dataset", "condition", "condition_role", "feature_scope", "feature_role", "feature_family", "feature_name", "region", "model_tier", "outcome", "predictor", "contrast", "n_total", "n_control", "n_covid", "warnings", "formula"]}
        common["fdr_scope"] = f"{common['condition']}|{common['feature_family']}|{common['model_tier']}"
        if plan.get("model_status") != "planned":
            row = {**common, "coef": np.nan, "std_error": np.nan, "ci_low": np.nan, "ci_high": np.nan, "p_value": np.nan, "q_value": np.nan, "hedges_g": np.nan, "hedges_g_ci_low": np.nan, "hedges_g_ci_high": np.nan, "model_status": "skipped", "skip_reason": plan.get("skip_reason", "skipped by design audit")}
            rows.append(row)
            diagnostics.append({**common, "model_status": "skipped", "skip_reason": row["skip_reason"], "condition_number": np.nan, "r_squared": np.nan, "aic": np.nan, "bic": np.nan, "max_abs_standardized_residual": np.nan, "max_leverage": np.nan, "max_cooks_distance": np.nan})
            continue
        try:
            model = smf.ols(formula=str(plan["formula"]), data=frame).fit(cov_type="HC3")
            term_candidates = [name for name in model.params.index if "group_harmonized" in name and "covid" in name]
            if not term_candidates:
                raise RuntimeError("group contrast term not found")
            term = term_candidates[0]
            ci = model.conf_int().loc[term]
            effects = compute_group_effect_sizes(frame)
            influence = model.get_influence()
            standardized_residuals = influence.resid_studentized_internal
            leverage = influence.hat_matrix_diag
            cooks = influence.cooks_distance[0]
            rows.append(
                {
                    **common,
                    "coef": float(model.params[term]),
                    "std_error": float(model.bse[term]),
                    "ci_low": float(ci.iloc[0]),
                    "ci_high": float(ci.iloc[1]),
                    "p_value": float(model.pvalues[term]),
                    "q_value": np.nan,
                    "hedges_g": effects["hedges_g"],
                    "hedges_g_ci_low": effects["hedges_g_ci_low"],
                    "hedges_g_ci_high": effects["hedges_g_ci_high"],
                    "mean_control": effects["mean_control"],
                    "mean_covid": effects["mean_covid"],
                    "model_status": "completed",
                    "skip_reason": "",
                }
            )
            diagnostics.append(
                {
                    **common,
                    "model_status": "completed",
                    "skip_reason": "",
                    "condition_number": float(model.condition_number),
                    "r_squared": float(model.rsquared),
                    "aic": float(model.aic),
                    "bic": float(model.bic),
                    "nobs": int(model.nobs),
                    "max_abs_standardized_residual": float(np.nanmax(np.abs(standardized_residuals))),
                    "max_leverage": float(np.nanmax(leverage)),
                    "max_cooks_distance": float(np.nanmax(cooks)),
                }
            )
        except Exception as exc:  # noqa: BLE001
            rows.append({**common, "coef": np.nan, "std_error": np.nan, "ci_low": np.nan, "ci_high": np.nan, "p_value": np.nan, "q_value": np.nan, "hedges_g": np.nan, "hedges_g_ci_low": np.nan, "hedges_g_ci_high": np.nan, "model_status": "failed", "skip_reason": str(exc)})
            diagnostics.append({**common, "model_status": "failed", "skip_reason": str(exc), "condition_number": np.nan, "r_squared": np.nan, "aic": np.nan, "bic": np.nan, "max_abs_standardized_residual": np.nan, "max_leverage": np.nan, "max_cooks_distance": np.nan})
    return pd.DataFrame(rows), pd.DataFrame(diagnostics)


def apply_fdr_correction(results: pd.DataFrame) -> pd.DataFrame:
    """Apply BH FDR within pre-specified condition-feature-family-model-tier scopes."""

    corrected = results.copy()
    if "fdr_scope" not in corrected.columns:
        corrected["fdr_scope"] = corrected["condition"].astype(str) + "|" + corrected["feature_family"].astype(str) + "|" + corrected["model_tier"].astype(str)
    corrected["q_value"] = np.nan
    completed = corrected["model_status"].eq("completed") if "model_status" in corrected.columns else pd.Series(True, index=corrected.index)
    for _, index in corrected[completed].groupby("fdr_scope").groups.items():
        corrected.loc[index, "q_value"] = _bh_fdr(corrected.loc[index, "p_value"])
    corrected["reject_fdr_0_05"] = corrected["q_value"].lt(0.05).fillna(False)
    return corrected


def collect_model_diagnostics(diagnostics: pd.DataFrame) -> pd.DataFrame:
    """Return model diagnostics table."""

    return diagnostics.copy()
