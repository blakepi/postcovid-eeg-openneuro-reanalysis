"""Run approved Phase 5A ds007823 models."""

# ruff: noqa: E501,I001,F401

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_semantics import load_ds007823_semantic_lock  # noqa: E402
from postcovid_eeg.modeling_lock import load_modeling_lock, validate_modeling_lock_for_phase5a  # noqa: E402
from postcovid_eeg.phase5a_models import apply_fdr_correction, collect_model_diagnostics, fit_approved_ols_hc3_models  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402

CONFIG_PATH = "config/ds007823_phase5a_inference.yaml"


def _descriptive_context(dataset: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for keys, frame in dataset.groupby(["feature_family", "feature_name", "region", "condition"], dropna=False):
        control = pd.to_numeric(frame.loc[frame["group_harmonized"] == "control", "feature_value"], errors="coerce").dropna()
        covid = pd.to_numeric(frame.loc[frame["group_harmonized"] == "covid", "feature_value"], errors="coerce").dropna()
        rows.append({"feature_family": keys[0], "feature_name": keys[1], "region": keys[2], "condition": keys[3], "n_control": len(control), "n_covid": len(covid), "mean_control": control.mean(), "sd_control": control.std(ddof=1), "median_control": control.median(), "iqr_control": control.quantile(0.75) - control.quantile(0.25), "mean_covid": covid.mean(), "sd_covid": covid.std(ddof=1), "median_covid": covid.median(), "iqr_covid": covid.quantile(0.75) - covid.quantile(0.25), "notes": "descriptive model context only; not standalone biological claim"})
    return pd.DataFrame(rows)


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    semantic = load_ds007823_semantic_lock(config["inputs"]["semantic_lock"])
    modeling_lock = load_modeling_lock(config["inputs"]["modeling_lock"])
    validate_modeling_lock_for_phase5a(modeling_lock, semantic)
    dataset = pd.read_csv(resolve_project_path(config["outputs"]["analysis_dataset"]))
    results, diagnostics = fit_approved_ols_hc3_models(dataset, config)
    corrected = apply_fdr_correction(results)
    diagnostics = collect_model_diagnostics(diagnostics)
    context = _descriptive_context(dataset)
    results.to_csv(resolve_project_path(config["outputs"]["model_results"]), index=False)
    corrected.to_csv(resolve_project_path(config["outputs"]["corrected_results"]), index=False)
    diagnostics.to_csv(resolve_project_path(config["outputs"]["diagnostics"]), index=False)
    context.to_csv(resolve_project_path(config["outputs"]["descriptive_context"]), index=False)
    provenance = make_provenance_record("scripts/32_run_phase5a_models.py", [CONFIG_PATH], {"models_attempted": len(results), "completed": int((results["status"] == "completed").sum()) if "status" in results else 0})
    write_provenance_json(provenance, resolve_project_path("results/logs/phase5a_modeling_provenance.json"))
    print(f"Phase 5A models complete: rows={len(results)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
