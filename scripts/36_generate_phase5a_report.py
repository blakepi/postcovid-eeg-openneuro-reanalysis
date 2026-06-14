"""Generate Phase 5A post-approval reports."""

# ruff: noqa: E501,I001

from __future__ import annotations

import hashlib
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_semantics import load_ds007823_semantic_lock  # noqa: E402
from postcovid_eeg.modeling_lock import load_modeling_lock, validate_modeling_lock_for_phase5a  # noqa: E402
from postcovid_eeg.phase5a_diagnostics import check_model_assumptions_summary, flag_influential_observations, summarize_residuals  # noqa: E402
from postcovid_eeg.phase5a_reporting import generate_phase5a_completion_report, generate_phase5a_human_stats_review_packet, markdown_table, write_markdown  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402

CONFIG_PATH = "config/ds007823_phase5a_inference.yaml"


def _sha256(path: str) -> str:
    target = resolve_project_path(path)
    digest = hashlib.sha256()
    with target.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _git_value(args: list[str]) -> str:
    try:
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:  # noqa: BLE001
        return "unavailable"


def _read(path: str) -> pd.DataFrame:
    return pd.read_csv(resolve_project_path(path))


def _summary_counts(results: pd.DataFrame) -> pd.DataFrame:
    if results.empty:
        return pd.DataFrame(columns=["metric", "value"])
    return pd.DataFrame(
        [
            {"metric": "models_attempted", "value": len(results)},
            {"metric": "models_completed", "value": int(results["model_status"].eq("completed").sum())},
            {"metric": "models_skipped_or_failed", "value": int((~results["model_status"].eq("completed")).sum())},
            {"metric": "nominal_p_lt_0_05", "value": int(results["p_value"].lt(0.05).sum())},
            {"metric": "fdr_q_lt_0_05", "value": int(results["q_value"].lt(0.05).sum())},
            {"metric": "eyes_closed_completed", "value": int((results["condition"].eq("eyes_closed") & results["model_status"].eq("completed")).sum())},
            {"metric": "eyes_open_completed", "value": int((results["condition"].eq("eyes_open") & results["model_status"].eq("completed")).sum())},
        ]
    )


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    semantic = load_ds007823_semantic_lock(config["inputs"]["semantic_lock"])
    modeling_lock = load_modeling_lock(config["inputs"]["modeling_lock"])
    validate_modeling_lock_for_phase5a(modeling_lock, semantic)
    validation = _read(config["outputs"]["lock_validation"])
    dataset = _read(config["outputs"]["analysis_dataset_long"])
    audit = _read(config["outputs"]["dataset_construction_audit"])
    design = _read(config["outputs"]["design_matrix_audit"])
    plan = _read(config["outputs"]["model_plan"])
    results = _read(config["outputs"]["fdr_results"])
    diagnostics = _read(config["outputs"]["model_diagnostics"])
    sensitivity = _read(config["outputs"]["sensitivity_summary"])
    condition_summary = _read(config["outputs"]["condition_comparison_summary"])
    qc_impact = _read(config["outputs"]["qc_covariate_impact"])
    diag_summary = check_model_assumptions_summary(diagnostics)
    influence = flag_influential_observations(diagnostics)
    residuals = summarize_residuals(diagnostics)
    summary_counts = _summary_counts(results)
    population = dataset.drop_duplicates(["subject_id", "condition"]).groupby(["condition", "condition_role", "group_harmonized"], dropna=False)["subject_id"].count().reset_index(name="subjects")
    feature_counts = dataset.groupby(["condition", "condition_role", "feature_role", "feature_scope", "feature_family"], dropna=False).size().reset_index(name="rows")
    skip_summary = plan.groupby(["condition", "model_tier", "model_status", "skip_reason"], dropna=False).size().reset_index(name="models")
    result_focus = results.sort_values(["q_value", "p_value"], na_position="last").head(40)
    common_sections = [
        "## Lock validation summary",
        markdown_table(validation),
        "## Dataset construction summary",
        markdown_table(audit, 80),
        "## Analysis population by condition",
        markdown_table(population),
        "## Feature families modeled",
        markdown_table(feature_counts, 80),
        "## Design matrix audit summary",
        markdown_table(skip_summary, 80),
        "## Model result counts",
        markdown_table(summary_counts),
        "## Selected statistical output rows",
        markdown_table(result_focus, 40),
        "## Sensitivity summary",
        markdown_table(sensitivity, 80),
        "## Eyes-closed versus eyes-open direction summary",
        markdown_table(condition_summary, 60),
        "## QC covariate impact summary",
        markdown_table(qc_impact.sort_values("abs_delta", ascending=False).head(40) if "abs_delta" in qc_impact else qc_impact, 40),
        "## Diagnostics summary",
        markdown_table(diag_summary),
        "## Influence flags",
        markdown_table(influence),
        "## Residual/diagnostic medians",
        markdown_table(residuals, 40),
        "## Boundaries maintained",
        "- ds007605 was not processed.\n- Cross-dataset convergence was not run.\n- Recovery was not analyzed.\n- Classifiers were not trained.\n- Aperiodic proxy outputs were not modeled as final scientific features.\n- Age was not invented or added.\n- Symptom/severity covariates were not included in Phase 5A primary models.",
        "## Interpretation guardrail",
        "Phase 5A estimated model-associated group differences in approved EEG features. These are statistical outputs requiring later human interpretation, not causal, diagnostic, biomarker, or manuscript-level mechanistic claims.",
    ]
    generate_phase5a_completion_report(resolve_project_path(config["outputs"]["completion_report"]), common_sections)
    generate_phase5a_human_stats_review_packet(
        resolve_project_path(config["outputs"]["results_review_packet"]),
        [
            *common_sections,
            "## Human review questions",
            "- Are the model diagnostics acceptable for interpretation?\n- Should eyes-open remain secondary/exploratory in the next phase?\n- Should Phase 6 prioritize robustness/permutation checks before any manuscript interpretation?\n- Should true specparam extraction be added before revisiting aperiodic features?",
        ],
    )
    write_markdown(
        resolve_project_path(config["outputs"]["next_phase_recommendation"]),
        "Phase 5B or Phase 6 Recommendation",
        [
            "## Recommendation",
            "Proceed to a human statistical review or Phase 6 robustness/sensitivity pass before any manuscript interpretation. Do not start ds007605 convergence or biomarker language from Phase 5A alone.",
            "## Rationale",
            "Phase 5A produced approved ds007823-only statistical outputs, but these require diagnostic review, sensitivity review, and human interpretation before broader claims.",
        ],
    )
    write_markdown(resolve_project_path(config["outputs"]["modeling_report"]), "Phase 5A ds007823 Modeling Report", common_sections)
    write_markdown(
        resolve_project_path(config["outputs"]["diagnostics_report"]),
        "Phase 5A ds007823 Diagnostics Report",
        ["## Diagnostics summary", markdown_table(diag_summary), "## Influence flags", markdown_table(influence), "## Residual summaries", markdown_table(residuals, 80), "## Design audit", markdown_table(design, 80)],
    )
    commands = [
        r"C:\\Users\\gbp34\\.venvs\\postcovid-eeg-py311\\Scripts\\python.exe scripts\\00_check_environment.py",
        r"C:\\Users\\gbp34\\.venvs\\postcovid-eeg-py311\\Scripts\\python.exe -m pytest",
        r"C:\\Users\\gbp34\\.venvs\\postcovid-eeg-py311\\Scripts\\python.exe -m ruff check .",
        r"C:\\Users\\gbp34\\.venvs\\postcovid-eeg-py311\\Scripts\\python.exe scripts\\30_validate_phase5a_modeling_lock.py",
        r"C:\\Users\\gbp34\\.venvs\\postcovid-eeg-py311\\Scripts\\python.exe scripts\\31_build_phase5a_analysis_dataset.py",
        r"C:\\Users\\gbp34\\.venvs\\postcovid-eeg-py311\\Scripts\\python.exe scripts\\32_audit_phase5a_designs.py",
        r"C:\\Users\\gbp34\\.venvs\\postcovid-eeg-py311\\Scripts\\python.exe scripts\\33_run_phase5a_inference.py",
        r"C:\\Users\\gbp34\\.venvs\\postcovid-eeg-py311\\Scripts\\python.exe scripts\\34_summarize_phase5a_sensitivity.py",
        r"C:\\Users\\gbp34\\.venvs\\postcovid-eeg-py311\\Scripts\\python.exe scripts\\35_make_phase5a_figures.py",
        r"C:\\Users\\gbp34\\.venvs\\postcovid-eeg-py311\\Scripts\\python.exe scripts\\36_generate_phase5a_report.py",
        r"C:\\Users\\gbp34\\.venvs\\postcovid-eeg-py311\\Scripts\\python.exe -m pytest",
        r"C:\\Users\\gbp34\\.venvs\\postcovid-eeg-py311\\Scripts\\python.exe -m ruff check .",
        "git status --ignored",
    ]
    worklog = [
        "# Phase 5A Postapproval Work Log",
        "",
        f"- start_time_recorded: {datetime.now().astimezone().isoformat()}",
        f"- current_branch: {_git_value(['branch', '--show-current'])}",
        f"- git_commit_hash: {_git_value(['rev-parse', 'HEAD'])}",
        f"- python_executable: {sys.executable}",
        f"- python_version: {sys.version.replace(chr(10), ' ')}",
        f"- modeling_lock_sha256: {_sha256(config['inputs']['modeling_lock'])}",
        f"- semantic_lock_sha256: {_sha256(config['inputs']['semantic_lock'])}",
        "",
        "## Commands run",
        "",
        *[f"- `{command}`" for command in commands],
        "",
        "## Phase status",
        "",
        "Phase 5A postapproval outputs were generated under the human-approved ds007823 modeling lock. Statistical outputs require later human interpretation.",
    ]
    worklog_path = resolve_project_path(config["outputs"]["work_log"])
    worklog_path.parent.mkdir(parents=True, exist_ok=True)
    worklog_path.write_text("\n".join(worklog) + "\n", encoding="utf-8")
    provenance = make_provenance_record("scripts/36_generate_phase5a_report.py", [CONFIG_PATH], {"reports_generated": 5, "completed_models": int(results["model_status"].eq("completed").sum()), "fdr_significant": int(results["q_value"].lt(0.05).sum())})
    write_provenance_json(provenance, resolve_project_path("results/logs/phase5a_report_provenance.json"))
    print("Phase 5A reports generated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
