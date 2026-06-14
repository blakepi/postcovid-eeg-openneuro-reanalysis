"""Run approved Phase 5A ds007823 inference."""

# ruff: noqa: E501,I001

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


def _write_csv(frame: pd.DataFrame, path: str) -> None:
    output = resolve_project_path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    semantic = load_ds007823_semantic_lock(config["inputs"]["semantic_lock"])
    modeling_lock = load_modeling_lock(config["inputs"]["modeling_lock"])
    validate_modeling_lock_for_phase5a(modeling_lock, semantic)
    dataset = pd.read_csv(resolve_project_path(config["outputs"]["analysis_dataset_long"]))
    plan = pd.read_csv(resolve_project_path(config["outputs"]["model_plan"]))
    results, diagnostics = fit_approved_ols_hc3_models(dataset, config, plan)
    fdr = apply_fdr_correction(results)
    diagnostics = collect_model_diagnostics(diagnostics)
    effect_cols = [column for column in ["dataset", "condition", "condition_role", "feature_scope", "feature_role", "feature_family", "feature_name", "region", "model_tier", "n_total", "n_control", "n_covid", "hedges_g", "hedges_g_ci_low", "hedges_g_ci_high", "mean_control", "mean_covid", "model_status", "skip_reason"] if column in fdr.columns]
    effects = fdr[effect_cols].copy()
    failures = fdr[~fdr["model_status"].eq("completed")].copy()
    _write_csv(results, config["outputs"]["model_results"])
    _write_csv(effects, config["outputs"]["effect_sizes"])
    _write_csv(fdr, config["outputs"]["fdr_results"])
    _write_csv(diagnostics, config["outputs"]["model_diagnostics"])
    _write_csv(failures, config["outputs"]["model_failures"])
    provenance = make_provenance_record("scripts/33_run_phase5a_inference.py", [CONFIG_PATH, config["outputs"]["analysis_dataset_long"], config["outputs"]["model_plan"]], {"models_attempted": len(fdr), "completed": int((fdr["model_status"] == "completed").sum()), "skipped_or_failed": int((fdr["model_status"] != "completed").sum())})
    write_provenance_json(provenance, resolve_project_path("results/logs/phase5a_inference_provenance.json"))
    print(f"Phase 5A inference complete: attempted={len(fdr)}, completed={int((fdr['model_status'] == 'completed').sum())}, skipped_or_failed={int((fdr['model_status'] != 'completed').sum())}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
