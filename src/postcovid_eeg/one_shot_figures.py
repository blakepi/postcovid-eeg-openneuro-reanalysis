"""Manuscript-style figures for the one-shot run."""

# ruff: noqa: E501

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402


def _save(path: str | Path) -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(output, dpi=160)
    plt.close()


def make_manuscript_figures(summary: pd.DataFrame, qc: pd.DataFrame, fdr: pd.DataFrame, diagnostics: pd.DataFrame, out_dir: str | Path) -> list[str]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths: list[str] = []

    plt.figure(figsize=(8, 4))
    steps = ["Metadata", "Raw read", "QC/features", "Phase 5A models", "Phase 5B review", "Manuscript package"]
    values = [169, 169, 194, 648, 648, 1]
    plt.bar(range(len(steps)), values)
    plt.xticks(range(len(steps)), steps, rotation=30, ha="right")
    plt.ylabel("Count")
    plt.title("Study flow and generated analysis products")
    path = out / "fig1_study_flow.png"
    _save(path)
    paths.append(str(path))

    qcs = qc.groupby(["condition", "qc_status"], dropna=False).size().reset_index(name="rows")
    pivot = qcs.pivot(index="condition", columns="qc_status", values="rows").fillna(0)
    pivot.plot(kind="bar", stacked=True, figsize=(9, 4))
    plt.ylabel("Subject-condition rows")
    plt.title("ds007823 QC attrition by condition")
    path = out / "fig2_qc_attrition.png"
    _save(path)
    paths.append(str(path))

    primary = fdr[(fdr["condition"].eq("eyes_closed")) & (fdr["model_tier"].eq("group_plus_sex_primary"))].sort_values(["q_value", "p_value"]).head(30)
    plt.figure(figsize=(9, max(4, len(primary) * 0.25)))
    if not primary.empty:
        labels = primary["feature_name"].astype(str) + " | " + primary["region"].astype(str)
        y = range(len(primary))
        plt.errorbar(primary["coef"], y, xerr=[primary["coef"] - primary["ci_low"], primary["ci_high"] - primary["coef"]], fmt="o")
        plt.axvline(0, linestyle="--", linewidth=1)
        plt.yticks(list(y), labels)
    plt.xlabel("Covid-vs-control coefficient")
    plt.title("Primary eyes-closed model estimates, smallest q-values shown")
    path = out / "fig3_primary_eyes_closed_effects_forest.png"
    _save(path)
    paths.append(str(path))

    fam = summary.groupby(["condition", "feature_family"], dropna=False)[["nominal_p_lt_0_05", "fdr_q_lt_0_05"]].sum().reset_index()
    fam["label"] = fam["condition"].astype(str) + " | " + fam["feature_family"].astype(str)
    plt.figure(figsize=(10, max(4, len(fam) * 0.3)))
    plt.barh(fam["label"], fam["nominal_p_lt_0_05"], label="nominal")
    plt.barh(fam["label"], fam["fdr_q_lt_0_05"], label="FDR")
    plt.legend()
    plt.xlabel("Count")
    plt.title("Feature-family nominal and FDR summary")
    path = out / "fig4_feature_family_summary.png"
    _save(path)
    paths.append(str(path))

    diag_counts = pd.DataFrame(
        {
            "flag": ["condition_number > 1000", "standardized residual > 3", "Cook distance > 1"],
            "models": [int(diagnostics["condition_number"].gt(1000).sum()), int(diagnostics["max_abs_standardized_residual"].gt(3).sum()), int(diagnostics["max_cooks_distance"].gt(1).sum())],
        }
    )
    plt.figure(figsize=(7, 4))
    plt.bar(diag_counts["flag"], diag_counts["models"])
    plt.xticks(rotation=20, ha="right")
    plt.ylabel("Models")
    plt.title("Diagnostic flags motivating reduced-model review")
    path = out / "fig5_sensitivity_or_diagnostics_summary.png"
    _save(path)
    paths.append(str(path))
    return paths
