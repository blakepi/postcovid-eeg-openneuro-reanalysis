"""Generate final one-shot completion report and manifest."""

# ruff: noqa: E501,I001

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import resolve_project_path  # noqa: E402
from postcovid_eeg.one_shot_reporting import markdown_table, write_manifest, write_markdown  # noqa: E402


def _git_value(args: list[str]) -> str:
    try:
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:  # noqa: BLE001
        return "unavailable"


def main() -> int:
    fdr = pd.read_csv(resolve_project_path("results/tables/one_shot_ds007823_reduced_model_fdr_results.csv"))
    recommendation = pd.read_csv(resolve_project_path("results/tables/one_shot_ds007823_final_model_recommendation.csv"))
    ds_decision = pd.read_csv(resolve_project_path("results/tables/one_shot_ds007605_rescue_decision.csv"))
    cross = pd.read_csv(resolve_project_path("results/tables/one_shot_cross_dataset_status.csv"))
    primary = fdr[(fdr["condition"].eq("eyes_closed")) & (fdr["model_tier"].eq("group_plus_sex_primary"))]
    secondary = fdr[(fdr["condition"].eq("eyes_open")) & (fdr["model_tier"].eq("group_plus_sex_primary"))]
    summary = pd.DataFrame(
        [
            {"metric": "primary_eyes_closed_models", "value": len(primary)},
            {"metric": "primary_eyes_closed_nominal_p_lt_0_05", "value": int(primary["p_value"].lt(0.05).sum())},
            {"metric": "primary_eyes_closed_fdr_q_lt_0_05", "value": int(primary["q_value"].lt(0.05).sum())},
            {"metric": "secondary_eyes_open_models", "value": len(secondary)},
            {"metric": "secondary_eyes_open_nominal_p_lt_0_05", "value": int(secondary["p_value"].lt(0.05).sum())},
            {"metric": "secondary_eyes_open_fdr_q_lt_0_05", "value": int(secondary["q_value"].lt(0.05).sum())},
        ]
    )
    outputs = sorted([*Path("docs").glob("one_shot*"), *Path("docs").glob("phase_6_ds007823*"), *Path("manuscript").glob("*"), *Path("results/tables").glob("one_shot*"), *Path("results/tables").glob("manuscript_table*"), *Path("results/tables/markdown").glob("table*"), *Path("results/figures/manuscript").glob("*")])
    manifest = write_manifest(outputs, resolve_project_path("results/tables/one_shot_final_output_manifest.csv"))
    sections = [
        "## Environment",
        f"- branch: `{_git_value(['branch', '--show-current'])}`\n- git commit: `{_git_value(['rev-parse', 'HEAD'])}`\n- python: `{sys.executable}`",
        "## ds007823 final model plan",
        markdown_table(recommendation),
        "## ds007823 final results",
        markdown_table(summary),
        "## ds007605 outcome",
        markdown_table(ds_decision),
        "## Cross-dataset outcome",
        markdown_table(cross),
        "## Manuscript package",
        "- `manuscript/postcovid_eeg_openneuro_manuscript.md`\n- `manuscript/postcovid_eeg_openneuro_supplement.md`\n- `manuscript/manuscript_asset_index.md`",
        "## Output manifest",
        markdown_table(manifest, 80),
        "## Cautious scientific interpretation",
        "No robust FDR-corrected group-associated spectral differences were detected in the final ds007823 primary eyes-closed model. This is a constrained FDR-negative result for the tested features/model, not evidence that post-COVID status has no EEG correlates. Eyes-open remains exploratory and ds007605 is deferred.",
    ]
    write_markdown(resolve_project_path("docs/one_shot_analysis_to_manuscript_completion_report.md"), "One-Shot Analysis-to-Manuscript Completion Report", sections)
    write_markdown(resolve_project_path("docs/one_shot_autonomous_decisions_log.md"), "One-Shot Autonomous Decisions Log", ["- Proceeded through internal stages without phase gates because prompt authorized autonomous continuation.", "- Selected group-plus-sex as ds007823 primary model based on diagnostics and interpretability, not p-values.", "- Kept ds007605 deferred because bounded rescue did not establish directly comparable full analysis readiness.", "- Deferred cross-dataset convergence because ds007605 was not defensibly comparable."])
    write_markdown(resolve_project_path("docs/one_shot_limitations_and_risk_register_update.md"), "One-Shot Limitations and Risk Register Update", ["- Missing age in ds007823 limits covariate adjustment.", "- Eyes-open attrition makes it exploratory.", "- ds007605 PVT context and pilot-only rescue limit cross-dataset claims.", "- No biomarker, diagnostic, or causal claims are supported.", "- Aperiodic proxy features remain deferred as final biological outputs."])
    print("One-shot final report generated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
