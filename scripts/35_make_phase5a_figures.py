"""Create Phase 5A QC-safe matplotlib figures."""

# ruff: noqa: E501,I001

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_semantics import load_ds007823_semantic_lock  # noqa: E402
from postcovid_eeg.modeling_lock import load_modeling_lock, validate_modeling_lock_for_phase5a  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402

CONFIG_PATH = "config/ds007823_phase5a_inference.yaml"


def _savefig(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(path, dpi=160)
    plt.close()


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    semantic = load_ds007823_semantic_lock(config["inputs"]["semantic_lock"])
    modeling_lock = load_modeling_lock(config["inputs"]["modeling_lock"])
    validate_modeling_lock_for_phase5a(modeling_lock, semantic)
    results = pd.read_csv(resolve_project_path(config["outputs"]["fdr_results"]))
    dataset = pd.read_csv(resolve_project_path(config["outputs"]["analysis_dataset_long"]))
    out_dir = resolve_project_path(config["outputs"]["figure_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)
    captions = ["# Phase 5A Figure Captions", "", "All Phase 5A figures are statistical/QC summaries only. Eyes-open panels are secondary/exploratory and all outputs require later human interpretation."]
    completed = results[results["model_status"].eq("completed")].copy()
    if not completed.empty:
        top = completed.sort_values(["q_value", "p_value"], na_position="last").head(30).copy()
        top["label"] = top["condition"].astype(str) + " | " + top["feature_name"].astype(str) + " | " + top["region"].astype(str) + " | " + top["model_tier"].astype(str)
        y = range(len(top))
        plt.figure(figsize=(10, max(5, len(top) * 0.25)))
        xerr = [top["coef"] - top["ci_low"], top["ci_high"] - top["coef"]]
        plt.errorbar(top["coef"], y, xerr=xerr, fmt="o")
        plt.axvline(0, linestyle="--", linewidth=1)
        plt.yticks(list(y), top["label"])
        plt.xlabel("Covid-vs-control coefficient")
        plt.title("Phase 5A model estimates, lowest q-values first")
        _savefig(out_dir / "phase5a_top_model_estimates.png")
        captions.append("\n## phase5a_top_model_estimates.png\nForest-style plot of selected model coefficients. This is not a biomarker or causal figure.")
        summary = completed.assign(nominal=completed["p_value"].lt(0.05), fdr=completed["q_value"].lt(0.05)).groupby("condition")[["nominal", "fdr"]].sum()
        summary.plot(kind="bar")
        plt.ylabel("Count")
        plt.title("Nominal and FDR-count summary by condition")
        _savefig(out_dir / "phase5a_fdr_summary.png")
        captions.append("\n## phase5a_fdr_summary.png\nCounts of nominal and FDR-adjusted statistical outputs by condition. Eyes-open is secondary/exploratory.")
    sample = dataset.drop_duplicates(["subject_id", "condition"]).groupby(["condition", "group_harmonized"])["subject_id"].count().unstack(fill_value=0)
    sample.plot(kind="bar")
    plt.ylabel("Subjects")
    plt.title("Phase 5A analysis subjects by condition and group")
    _savefig(out_dir / "phase5a_subject_counts.png")
    captions.append("\n## phase5a_subject_counts.png\nAnalysis population by approved condition and group; recovery and ds007605 are not included.")
    caption_path = out_dir / "captions.md"
    caption_path.write_text("\n".join(captions) + "\n", encoding="utf-8")
    provenance = make_provenance_record("scripts/35_make_phase5a_figures.py", [CONFIG_PATH, config["outputs"]["fdr_results"], config["outputs"]["analysis_dataset_long"]], {"figure_dir": str(out_dir), "figures": sorted(path.name for path in out_dir.glob("*.png"))})
    write_provenance_json(provenance, resolve_project_path("results/logs/phase5a_figures_provenance.json"))
    print(f"Phase 5A figures written to {out_dir}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
