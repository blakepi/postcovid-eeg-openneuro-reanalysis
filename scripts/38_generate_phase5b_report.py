"""Generate Phase 5B statistical review reports."""

# ruff: noqa: E501,I001

from __future__ import annotations

import platform
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.phase5b_reporting import markdown_table, write_phase5b_report  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402

CONFIG_PATH = "config/ds007823_phase5b_statistical_review.yaml"


def _read(path: str) -> pd.DataFrame:
    return pd.read_csv(resolve_project_path(path))


def _git_value(args: list[str]) -> str:
    try:
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:  # noqa: BLE001
        return "unavailable"


def _recommendation(classification: pd.DataFrame, readiness: pd.DataFrame) -> str:
    unstable = classification["robustness_class"].astype(str).str.contains("unstable", case=False).sum()
    fdr_hits = classification["q_value"].lt(0.05).sum()
    eyes_closed_nominal = classification[classification["condition"].eq("eyes_closed")]["p_value"].lt(0.05).sum()
    if unstable > 0:
        return "Phase 5C targeted robustness/model-review is recommended before manuscript interpretation, with special attention to diagnostic flags and influence-sensitive rows. Eyes-closed may be reviewed as FDR-negative only with diagnostic caveats."
    if fdr_hits == 0 and eyes_closed_nominal == 0:
        return "Proceed to cautious human interpretation of the primary eyes-closed FDR-negative pattern, while keeping eyes-open descriptive/exploratory."
    return "Proceed to human statistical review before any interpretation; do not proceed directly to manuscript claims."


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    validation = _read(config["outputs"]["input_validation"])
    diagnostic_summary = _read(config["outputs"]["diagnostic_summary"])
    family = _read(config["outputs"]["model_family_summary"])
    sensitivity = _read(config["outputs"]["sensitivity_results"])
    feasibility = _read(config["outputs"]["sensitivity_feasibility"])
    classification = _read(config["outputs"]["robustness_classification"])
    readiness = _read(config["outputs"]["interpretation_readiness"])
    result_counts = pd.DataFrame(
        [
            {"metric": "models_reviewed", "value": len(classification)},
            {"metric": "fdr_q_lt_0_05", "value": int(classification["q_value"].lt(0.05).sum())},
            {"metric": "nominal_p_lt_0_05", "value": int(classification["p_value"].lt(0.05).sum())},
            {"metric": "eyes_closed_nominal_p_lt_0_05", "value": int(classification[classification["condition"].eq("eyes_closed")]["p_value"].lt(0.05).sum())},
            {"metric": "eyes_open_nominal_p_lt_0_05", "value": int(classification[classification["condition"].eq("eyes_open")]["p_value"].lt(0.05).sum())},
        ]
    )
    class_summary = classification.groupby(["condition", "condition_role", "robustness_class"], dropna=False).size().reset_index(name="models")
    readiness_summary = readiness.groupby(["condition", "condition_role", "interpretation_readiness_class"], dropna=False)["models"].sum().reset_index()
    sensitivity_summary = sensitivity.groupby(["sensitivity_check", "status"], dropna=False).size().reset_index(name="rows")
    recommendation_text = _recommendation(classification, readiness)
    sections = [
        "## Phase 5A input validation",
        markdown_table(validation, 80),
        "## Result counts",
        markdown_table(result_counts),
        "## Diagnostic summary",
        markdown_table(diagnostic_summary, 80),
        "## Family/tier summary",
        markdown_table(family, 80),
        "## Sensitivity feasibility",
        markdown_table(feasibility, 40),
        "## Sensitivity result summary",
        markdown_table(sensitivity_summary, 80),
        "## Robustness classification summary",
        markdown_table(class_summary, 80),
        "## Interpretation-readiness summary",
        markdown_table(readiness_summary, 80),
        "## Review conclusion",
        recommendation_text,
        "## Guardrails",
        "- No ds007605 processing was performed.\n- No cross-dataset convergence was performed.\n- No recovery analysis was performed.\n- No classifiers were trained.\n- No aperiodic proxy final modeling was performed.\n- No biomarker, diagnostic, causal, or manuscript-level mechanistic claims are made.",
    ]
    write_phase5b_report(resolve_project_path(config["outputs"]["completion_report"]), "Phase 5B ds007823 Statistical Review Completion Report", sections)
    write_phase5b_report(
        resolve_project_path(config["outputs"]["human_review_packet"]),
        "Phase 5B ds007823 Human Statistical Review Packet",
        [
            *sections,
            "## Human review questions",
            "- Should Phase 5C rerun a reduced model plan for high-condition-number tiers?\n- Are influence-sensitive rows acceptable for descriptive review only?\n- Should eyes-open remain exploratory-only in all future reporting?\n- Is the primary eyes-closed FDR-negative pattern ready for cautious interpretation with diagnostic caveats?",
        ],
    )
    write_phase5b_report(
        resolve_project_path(config["outputs"]["phase6_recommendation"]),
        "Phase 6 ds007823 Interpretation or Revision Recommendation",
        [
            "## Recommendation",
            recommendation_text,
            "## Boundary",
            "Do not proceed to Phase 6 manuscript-style interpretation until a human statistical reviewer accepts the diagnostic and sensitivity caveats documented in Phase 5B.",
        ],
    )
    commands = [
        r"C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe scripts\00_check_environment.py",
        r"C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe -m pytest",
        r"C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe -m ruff check .",
        r"C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe scripts\34_validate_phase5b_inputs.py",
        r"C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe scripts\35_review_phase5a_results.py",
        r"C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe scripts\36_run_phase5b_sensitivity.py",
        r"C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe scripts\37_classify_phase5b_robustness.py",
        r"C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe scripts\38_generate_phase5b_report.py",
        r"C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe -m pytest",
        r"C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe -m ruff check .",
    ]
    worklog = [
        "# Phase 5B Work Log",
        "",
        f"- start_time_recorded: {datetime.now().astimezone().isoformat()}",
        f"- branch: {_git_value(['branch', '--show-current'])}",
        f"- git_commit: {_git_value(['rev-parse', 'HEAD'])}",
        f"- python_executable: {sys.executable}",
        f"- python_version: {sys.version.replace(chr(10), ' ')}",
        f"- os_platform: {platform.platform()}",
        f"- phase5a_files_found: {not validation['status'].eq('fail').any()}",
        "",
        "## Commands run",
        "",
        *[f"- `{command}`" for command in commands],
        "",
        "## Recommendation",
        "",
        recommendation_text,
    ]
    worklog_path = resolve_project_path(config["outputs"]["work_log"])
    worklog_path.parent.mkdir(parents=True, exist_ok=True)
    worklog_path.write_text("\n".join(worklog) + "\n", encoding="utf-8")
    provenance = make_provenance_record("scripts/38_generate_phase5b_report.py", [CONFIG_PATH], {"classification_rows": len(classification), "recommendation": recommendation_text})
    write_provenance_json(provenance, resolve_project_path("results/logs/phase5b_report_provenance.json"))
    print("Phase 5B reports generated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
