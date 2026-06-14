"""Reduced-model and synthesis helpers for the one-shot run."""

# ruff: noqa: E501,I001

from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf


MODEL_SPECS = {
    "group_only_reference": [],
    "group_plus_sex_primary": ["sex"],
    "sex_plus_clean_time_sensitivity": ["sex", "z_effective_clean_data_seconds"],
    "sex_plus_rejected_fraction_sensitivity": ["sex", "z_rejected_epoch_fraction"],
    "sex_plus_bad_channel_sensitivity": ["sex", "z_bad_channel_fraction"],
    "sex_plus_qc_burden_sensitivity": ["sex", "z_qc_burden_index"],
}


def add_standardized_qc_covariates(dataset: pd.DataFrame) -> pd.DataFrame:
    frame = dataset.copy()
    for column in ["effective_clean_data_seconds", "rejected_epoch_fraction", "bad_channel_fraction"]:
        values = pd.to_numeric(frame[column], errors="coerce")
        z = values.groupby(frame["condition"]).transform(lambda x: (x - x.mean()) / x.std(ddof=0) if x.std(ddof=0) else 0.0)
        frame[f"z_{column}"] = z.fillna(0.0)
    frame["z_qc_burden_index"] = (-frame["z_effective_clean_data_seconds"] + frame["z_rejected_epoch_fraction"] + frame["z_bad_channel_fraction"]) / 3
    return frame


def _design_matrix(frame: pd.DataFrame, covariates: list[str]) -> pd.DataFrame:
    design = pd.DataFrame(index=frame.index)
    design["Intercept"] = 1.0
    design["group_covid"] = frame["group_harmonized"].astype(str).eq("covid").astype(float)
    if "sex" in covariates:
        design["sex_M"] = frame["sex"].astype(str).eq("M").astype(float)
    for covariate in covariates:
        if covariate != "sex":
            design[covariate] = pd.to_numeric(frame[covariate], errors="coerce")
    return design


def _max_vif(design: pd.DataFrame) -> float:
    predictors = [col for col in design.columns if col != "Intercept"]
    if len(predictors) < 2:
        return float("nan")
    values = design.astype(float)
    out = []
    for target in predictors:
        y = values[target].to_numpy()
        x = values[[col for col in values.columns if col != target]].to_numpy()
        beta, *_ = np.linalg.lstsq(x, y, rcond=None)
        pred = x @ beta
        ss_res = float(np.sum((y - pred) ** 2))
        ss_tot = float(np.sum((y - y.mean()) ** 2))
        if ss_tot <= 0:
            out.append(float("inf"))
        else:
            r2 = max(0.0, min(1.0, 1 - ss_res / ss_tot))
            out.append(float("inf") if r2 >= 0.999999 else 1 / (1 - r2))
    return float(np.nanmax(out)) if out else float("nan")


def _formula(covariates: list[str]) -> str:
    terms = ['C(group_harmonized, Treatment(reference="control"))']
    if "sex" in covariates:
        terms.append('C(sex, Treatment(reference="F"))')
    terms.extend(c for c in covariates if c != "sex")
    return "feature_value ~ " + " + ".join(terms)


def design_diagnostics(dataset: pd.DataFrame) -> pd.DataFrame:
    rows = []
    subject_design = dataset.drop_duplicates(["subject_id", "condition"]).copy()
    for condition, cframe in subject_design.groupby("condition", dropna=False):
        for tier, covariates in MODEL_SPECS.items():
            design = _design_matrix(cframe, covariates)
            rank = int(np.linalg.matrix_rank(design.to_numpy(dtype=float)))
            n_columns = int(design.shape[1])
            rows.append(
                {
                    "condition": condition,
                    "model_tier": tier,
                    "n_subjects": int(cframe["subject_id"].nunique()),
                    "n_control": int(cframe.loc[cframe["group_harmonized"].eq("control"), "subject_id"].nunique()),
                    "n_covid": int(cframe.loc[cframe["group_harmonized"].eq("covid"), "subject_id"].nunique()),
                    "n_columns": n_columns,
                    "rank": rank,
                    "full_rank": rank == n_columns,
                    "condition_number": float(np.linalg.cond(design.to_numpy(dtype=float))),
                    "max_vif": _max_vif(design),
                    "formula": _formula(covariates),
                    "selection_role": "primary" if tier == "group_plus_sex_primary" else ("reference" if tier == "group_only_reference" else "sensitivity"),
                    "selection_basis": "diagnostic stability and preapproved interpretability; not p-value or effect size",
                }
            )
    return pd.DataFrame(rows)


def _hedges(frame: pd.DataFrame) -> dict[str, float]:
    control = pd.to_numeric(frame.loc[frame["group_harmonized"].eq("control"), "feature_value"], errors="coerce").dropna()
    covid = pd.to_numeric(frame.loc[frame["group_harmonized"].eq("covid"), "feature_value"], errors="coerce").dropna()
    if len(control) < 2 or len(covid) < 2:
        return {"hedges_g": np.nan, "hedges_g_ci_low": np.nan, "hedges_g_ci_high": np.nan}
    pooled = np.sqrt(((len(control) - 1) * control.var(ddof=1) + (len(covid) - 1) * covid.var(ddof=1)) / (len(control) + len(covid) - 2))
    d = (covid.mean() - control.mean()) / pooled if pooled else np.nan
    g = d * (1 - (3 / (4 * (len(control) + len(covid)) - 9)))
    se = np.sqrt((len(control) + len(covid)) / (len(control) * len(covid)) + (g**2 / (2 * (len(control) + len(covid) - 2))))
    return {"hedges_g": g, "hedges_g_ci_low": g - 1.96 * se, "hedges_g_ci_high": g + 1.96 * se}


def run_reduced_models(dataset: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows = []
    diagnostics = []
    for keys, frame in dataset.groupby(["condition", "condition_role", "feature_scope", "feature_role", "feature_family", "feature_name", "region"], dropna=False):
        for tier, covariates in MODEL_SPECS.items():
            formula = _formula(covariates)
            common = {
                "dataset": "ds007823",
                "condition": keys[0],
                "condition_role": keys[1],
                "feature_scope": keys[2],
                "feature_role": keys[3],
                "feature_family": keys[4],
                "feature_name": keys[5],
                "region": keys[6],
                "model_tier": tier,
                "formula": formula,
                "selection_role": "primary" if tier == "group_plus_sex_primary" else ("reference" if tier == "group_only_reference" else "sensitivity"),
                "n_total": int(frame["subject_id"].nunique()),
                "n_control": int(frame.loc[frame["group_harmonized"].eq("control"), "subject_id"].nunique()),
                "n_covid": int(frame.loc[frame["group_harmonized"].eq("covid"), "subject_id"].nunique()),
            }
            try:
                model = smf.ols(formula=formula, data=frame).fit(cov_type="HC3")
                term = [name for name in model.params.index if "group_harmonized" in name and "covid" in name][0]
                ci = model.conf_int().loc[term]
                effects = _hedges(frame)
                rows.append({**common, "coef": float(model.params[term]), "std_error": float(model.bse[term]), "ci_low": float(ci.iloc[0]), "ci_high": float(ci.iloc[1]), "p_value": float(model.pvalues[term]), **effects, "model_status": "completed", "skip_reason": ""})
                influence = model.get_influence()
                diagnostics.append({**common, "condition_number": float(model.condition_number), "r_squared": float(model.rsquared), "max_abs_standardized_residual": float(np.nanmax(np.abs(influence.resid_studentized_internal))), "max_cooks_distance": float(np.nanmax(influence.cooks_distance[0])), "model_status": "completed"})
            except Exception as exc:  # noqa: BLE001
                rows.append({**common, "coef": np.nan, "std_error": np.nan, "ci_low": np.nan, "ci_high": np.nan, "p_value": np.nan, "hedges_g": np.nan, "hedges_g_ci_low": np.nan, "hedges_g_ci_high": np.nan, "model_status": "failed", "skip_reason": str(exc)})
                diagnostics.append({**common, "condition_number": np.nan, "r_squared": np.nan, "max_abs_standardized_residual": np.nan, "max_cooks_distance": np.nan, "model_status": "failed"})
    return pd.DataFrame(rows), pd.DataFrame(diagnostics)


def apply_fdr(results: pd.DataFrame) -> pd.DataFrame:
    frame = results.copy()
    frame["fdr_scope"] = frame["condition"].astype(str) + "|" + frame["feature_family"].astype(str) + "|" + frame["model_tier"].astype(str)
    frame["q_value"] = np.nan
    for _, index in frame[frame["model_status"].eq("completed")].groupby("fdr_scope").groups.items():
        p = pd.to_numeric(frame.loc[index, "p_value"], errors="coerce")
        valid = p.dropna().sort_values()
        if valid.empty:
            continue
        adjusted = valid * len(valid) / np.arange(1, len(valid) + 1)
        adjusted = adjusted.iloc[::-1].cummin().iloc[::-1].clip(upper=1)
        frame.loc[adjusted.index, "q_value"] = adjusted
    frame["reject_fdr_0_05"] = frame["q_value"].lt(0.05).fillna(False)
    return frame


def final_model_recommendation(design: pd.DataFrame, diagnostics: pd.DataFrame) -> pd.DataFrame:
    selected = "group_plus_sex_primary"
    old_issue = "Phase 5B found simultaneous QC-adjusted tier instability; one-shot diagnostics use single-QC sensitivity terms instead."
    selected_diag = design[design["model_tier"].eq(selected)]
    return pd.DataFrame(
        [
            {
                "selected_primary_model": selected,
                "formula": 'feature_value ~ group_harmonized + sex',
                "reference_model": "group_only_reference",
                "qc_sensitivity_models": "single standardized QC covariate models plus QC burden index",
                "selection_basis": "preapproved interpretability, sex availability, age unavailable, and lower design complexity; not p-value, q-value, effect size magnitude, or desired direction",
                "diagnostic_summary": f"max condition number for selected primary design={selected_diag['condition_number'].max():.3f}; {old_issue}",
                "interpretation_policy": "Use group-plus-sex as primary for ds007823 eyes-closed; eyes-open remains exploratory; FDR required for positive claims.",
            }
        ]
    )


def summarize_final_results(fdr: pd.DataFrame) -> dict[str, pd.DataFrame]:
    primary = fdr[fdr["model_tier"].eq("group_plus_sex_primary")].copy()
    summary = (
        primary.assign(nominal=primary["p_value"].lt(0.05), fdr=primary["q_value"].lt(0.05))
        .groupby(["condition", "condition_role"], dropna=False)
        .agg(models=("model_status", "size"), nominal_p_lt_0_05=("nominal", "sum"), fdr_q_lt_0_05=("fdr", "sum"), median_abs_hedges_g=("hedges_g", lambda x: x.abs().median()))
        .reset_index()
    )
    family = (
        primary.assign(nominal=primary["p_value"].lt(0.05), fdr=primary["q_value"].lt(0.05))
        .groupby(["condition", "condition_role", "feature_family"], dropna=False)
        .agg(models=("model_status", "size"), nominal_p_lt_0_05=("nominal", "sum"), fdr_q_lt_0_05=("fdr", "sum"), median_abs_hedges_g=("hedges_g", lambda x: x.abs().median()))
        .reset_index()
    )
    return {"summary": summary, "primary": primary[primary["condition"].eq("eyes_closed")], "secondary": primary[primary["condition"].eq("eyes_open")], "family": family}
