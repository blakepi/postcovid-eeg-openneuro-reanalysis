"""Generate Phase 4B modeling-unlock reports and Phase 5 recommendation."""

# ruff: noqa: E501,I001,F401

from __future__ import annotations

import platform
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_semantics import load_ds007823_semantic_lock, semantic_lock_hash  # noqa: E402
from postcovid_eeg.modeling_lock import compute_file_hash, load_modeling_lock  # noqa: E402
from postcovid_eeg.modeling_reporting import (  # noqa: E402
    NO_INFERENCE_SENTENCE,
    human_approval_checklist,
    markdown_table,
    write_report,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402

CONFIG_PATH = "config/ds007823_statistical_analysis_plan.yaml"


def _git(args: list[str]) -> str:
    result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, check=False)
    if result.returncode == 0 and result.stdout.strip():
        return result.stdout.strip()
    return "unavailable"


def _read(path: str) -> pd.DataFrame:
    target = resolve_project_path(path)
    return pd.read_csv(target) if target.exists() else pd.DataFrame()


def _counts(frame: pd.DataFrame, column: str) -> dict[str, int]:
    if frame.empty or column not in frame:
        return {}
    return {str(key): int(value) for key, value in frame[column].fillna("<NA>").astype(str).value_counts().to_dict().items()}


def _matrix_row(component: str, status: str, evidence: str, blockers: str, action: str, permission: str, notes: str) -> dict[str, str]:
    return {
        "component": component,
        "status": status,
        "evidence": evidence,
        "blockers": blockers,
        "recommended_action": action,
        "phase5_permission_required": permission,
        "notes": notes,
    }


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    semantic = load_ds007823_semantic_lock(config["inputs"]["semantic_lock"])
    modeling_lock = load_modeling_lock(config["inputs"]["modeling_lock"])
    lock_validation = _read("results/tables/phase4b_ds007823_lock_validation.csv")
    candidate = _read("results/tables/phase4b_ds007823_model_candidate_features_long.csv")
    primary = _read("results/tables/phase4b_ds007823_primary_eyes_closed_candidate_features.csv")
    secondary = _read("results/tables/phase4b_ds007823_secondary_eyes_open_candidate_features.csv")
    excluded = _read("results/tables/phase4b_ds007823_deferred_or_excluded_rows.csv")
    proxy = _read("results/tables/phase4b_ds007823_aperiodic_proxy_deferred_rows.csv")
    feature_ready = _read("results/tables/phase4b_ds007823_feature_family_readiness.csv")
    design = _read("results/tables/phase4b_ds007823_design_matrix_audit.csv")
    covariates = _read("results/tables/phase4b_ds007823_covariate_availability.csv")
    manifest = _read("results/tables/phase4b_ds007823_analysis_set_manifest.csv")
    ready_design = bool(design.get("full_rank", pd.Series(dtype=bool)).all()) if not design.empty else False
    phase5_matrix = pd.DataFrame(
        [
            _matrix_row("semantic lock", "ready_pending_human_approval", f"hash={semantic_lock_hash(semantic)}; status={semantic.get('status')}", "none for ds007823 gate", "retain lock and approve Phase 5 explicitly", "yes", "Semantic approval does not itself enable inference."),
            _matrix_row("modeling lock", "blocked", f"status={modeling_lock.get('status')}", "run_inferential_statistics=false", "human must edit modeling lock before Phase 5", "yes", "Phase 4B intentionally keeps inference disabled."),
            _matrix_row("raw reading", "ready_pending_human_approval", "Phase 4A confirmed 169/169 loaded", "none identified", "carry audit into Phase 5", "yes", "No raw files processed in Phase 4B."),
            _matrix_row("preprocessing QC", "conditional_ready", f"candidate_subject_conditions={candidate.drop_duplicates(['subject_id', 'condition']).shape[0] if not candidate.empty else 0}", "excluded rows require approved policy", "approve exclusion rules", "yes", "Technical QC only."),
            _matrix_row("clean-time invariants", "ready_pending_human_approval", "Phase 4A invariant audit passed", "none identified", "keep effective_clean_data_seconds as official metric", "yes", "Naive epoch seconds remain audit-only."),
            _matrix_row("eyes-closed condition", "ready_pending_human_approval", f"rows={len(primary)}; subjects={primary['subject_id'].nunique() if not primary.empty else 0}", "requires human primary-condition approval", "approve as primary candidate", "yes", "No outcome modeling run."),
            _matrix_row("eyes-open condition", "conditional_ready", f"rows={len(secondary)}; subjects={secondary['subject_id'].nunique() if not secondary.empty else 0}", "lower retention", "decide secondary/exploratory/QC-only", "yes", "No outcome modeling run."),
            _matrix_row("recovery condition", "defer", "semantic lock recovery deferred", "not approved", "keep excluded", "yes", "Recovery absent from candidate tables."),
            _matrix_row("group labels", "ready_pending_human_approval", "Control/control and Covid/covid present", "biological interpretation locked", "approve Phase 5 use", "yes", "No group effects computed."),
            _matrix_row("sex covariate", "ready_pending_human_approval", "sex present in candidate rows", "none identified", "approve model tier", "yes", "No sex-effect inference."),
            _matrix_row("age covariate", "not_supported", "age absent/unavailable", "cannot adjust for age unless externally verified", "document limitation", "yes", "No imputation performed."),
            _matrix_row("QC covariates", "conditional_ready", "clean time/rejection/bad channel covariates available", "interpretation requires model-tier approval", "approve sensitivity model tier", "yes", "Predictor-only design audit only."),
            _matrix_row("frontal/central theta", "ready_pending_human_approval", "feature readiness table generated", "human feature approval required", "approve primary family", "yes", "No feature group comparison."),
            _matrix_row("slowing index", "ready_pending_human_approval", "feature readiness table generated", "human feature approval required", "approve primary family", "yes", "No feature group comparison."),
            _matrix_row("posterior alpha", "ready_pending_human_approval", "feature readiness table generated", "human feature approval required", "approve primary family", "yes", "No feature group comparison."),
            _matrix_row("individual alpha frequency", "ready_pending_human_approval", "feature readiness table generated", "human feature approval required", "approve primary family", "yes", "No feature group comparison."),
            _matrix_row("aperiodic proxy", "defer", f"deferred_rows={len(proxy)}", "proxy-only output not final specparam", "exclude or run Phase 4C true specparam", "yes", "Do not model proxy rows."),
            _matrix_row("multiple testing plan", "needs_human_review", "draft FDR within feature family", "scope not human-approved", "approve correction scope", "yes", "No p-values generated."),
            _matrix_row("design matrix rank", "ready_pending_human_approval" if ready_design else "needs_human_review", f"all_full_rank={ready_design}", "review any rank issues", "approve model tiers", "yes", "Predictor-only; no outcomes included."),
            _matrix_row("excluded rows", "needs_human_review", f"excluded_subject_condition_rows={len(excluded)}", "human exclusion policy required", "approve exclusions", "yes", "Rows preserved with reasons."),
            _matrix_row("provenance/hashes", "ready_pending_human_approval", f"manifest_rows={len(manifest)}", "none identified", "retain hashes", "yes", "Frozen table hashes recorded."),
            _matrix_row("Phase 5 inference permission", "blocked", "run_inferential_statistics=false", "human approval absent", "do not proceed until lock updated", "yes", "Phase 4B does not enable inference."),
        ]
    )
    phase5_matrix.to_csv(resolve_project_path("results/tables/phase5_ds007823_inference_readiness_matrix.csv"), index=False)
    now = datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    commands = [
        "python scripts\\00_check_environment.py",
        "python -m pytest",
        "python -m ruff check .",
        "python scripts\\25_validate_modeling_lock.py --dataset ds007823",
        "python scripts\\26_build_ds007823_model_candidate_tables.py",
        "python scripts\\27_audit_ds007823_feature_readiness_for_modeling.py",
        "python scripts\\28_build_ds007823_design_matrix_audit.py",
        "python scripts\\29_generate_phase4b_modeling_unlock_report.py",
        "python -m pytest",
        "python -m ruff check .",
    ]
    worklog = resolve_project_path("docs/phase_4b_work_log.md")
    worklog.parent.mkdir(parents=True, exist_ok=True)
    worklog.write_text(
        "# Phase 4B Work Log\n\n"
        f"- Start/report generation time UTC: {now}\n"
        f"- Current working directory: `{ROOT}`\n"
        f"- Current git branch: `{_git(['git', 'branch', '--show-current'])}`\n"
        f"- Current git commit: `{_git(['git', 'rev-parse', 'HEAD'])}`\n"
        f"- Python executable: `{sys.executable}`\n"
        f"- Python version: `{sys.version.split()[0]}`\n"
        f"- OS/platform: `{platform.platform()}`\n"
        f"- Semantic-lock hash: `{semantic_lock_hash(semantic)}`\n"
        "- Inference enabled: `false`\n\n"
        + "## Commands\n\n"
        + "\n".join(f"- `{command}`" for command in commands)
        + "\n",
        encoding="utf-8",
    )
    summary_sections = [
        "## Lock validation",
        markdown_table(lock_validation),
        "## Candidate analysis set summary",
        f"- eyes_closed rows: {len(primary)}; subjects: {primary['subject_id'].nunique() if not primary.empty else 0}",
        f"- eyes_open rows: {len(secondary)}; subjects: {secondary['subject_id'].nunique() if not secondary.empty else 0}",
        f"- deferred/excluded subject-condition rows: {len(excluded)}",
        f"- aperiodic proxy rows deferred: {len(proxy)}",
        "## Feature readiness status counts",
        f"`{_counts(feature_ready, 'phase5_feature_readiness_status')}`",
        "## Design audit",
        markdown_table(design, 40),
        "## Human decisions required",
        human_approval_checklist(),
    ]
    write_report(resolve_project_path("docs/phase_4b_ds007823_modeling_unlock_completion_report.md"), "Phase 4B ds007823 Modeling-Unlock Completion Report", summary_sections)
    write_report(
        resolve_project_path("docs/phase_4b_ds007823_human_modeling_unlock_packet.md"),
        "Phase 4B ds007823 Human Modeling-Unlock Packet",
        [
            "## Dataset and permissions",
            f"- Dataset included: ds007823 only. ds007605 disabled. Cross-dataset convergence disabled. Recovery disabled. Inference disabled. Semantic-lock hash `{semantic_lock_hash(semantic)}`. Modeling-lock status `{modeling_lock.get('status')}`.",
            "## Candidate analysis set",
            f"- eyes_closed eligible subjects: {primary['subject_id'].nunique() if not primary.empty else 0}.",
            f"- eyes_open eligible subjects: {secondary['subject_id'].nunique() if not secondary.empty else 0}.",
            f"- excluded/deferred subject-condition rows: {len(excluded)}.",
            f"- aperiodic proxy rows deferred: {len(proxy)}.",
            "- Group and sex variables are present in candidate rows. Age is unavailable in ds007823 metadata.",
            "## Recommended primary analysis",
            "Approve eyes-closed as the Phase 5 primary candidate; keep eyes-open secondary/exploratory or QC-only pending human review.",
            "## Feature families to approve",
            markdown_table(feature_ready, 50),
            "## Covariates to approve",
            markdown_table(covariates, 40),
            "## Required human decisions before Phase 5",
            human_approval_checklist(),
        ],
    )
    write_report(
        resolve_project_path("docs/phase_5_ds007823_inference_readiness_recommendation.md"),
        "Phase 5 ds007823 Inference Readiness Recommendation",
        [
            "Recommendation: conditional. Phase 5 may proceed only after human approval and a modeling-lock update that explicitly authorizes inference.",
            markdown_table(phase5_matrix, 60),
        ],
    )
    write_report(
        resolve_project_path("results/reports/phase4b_ds007823_modeling_readiness_report.md"),
        "Phase 4B ds007823 Modeling Readiness Report",
        [markdown_table(phase5_matrix, 60)],
    )
    provenance = make_provenance_record(
        "scripts/29_generate_phase4b_modeling_unlock_report.py",
        [CONFIG_PATH, config["inputs"]["modeling_lock"]],
        {
            "candidate_rows": len(candidate),
            "primary_rows": len(primary),
            "secondary_rows": len(secondary),
            "proxy_deferred_rows": len(proxy),
            "modeling_lock_hash": compute_file_hash(config["inputs"]["modeling_lock"]),
            "inference_enabled": False,
        },
    )
    write_provenance_json(provenance, resolve_project_path("results/logs/phase4b_report_provenance.json"))
    print("Phase 4B reports and Phase 5 readiness recommendation generated. Recommendation: conditional; inference remains disabled.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
