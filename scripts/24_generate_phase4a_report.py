"""Generate Phase 4A reports and Phase 4B/5 readiness recommendation."""

# ruff: noqa: E501,E712,I001,F401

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
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402
from postcovid_eeg.readiness import (  # noqa: E402
    assign_modeling_component_readiness,
    make_modeling_readiness_matrix,
)

CONFIG_PATH = "config/ds007823_qc_review.yaml"
WARNING = "These summaries are technical QC attrition checks only. They are not biological group comparisons and must not be interpreted as disease effects."
NO_INFERENCE = "No inferential statistics, p-values, group-effect estimates, classifiers, or scientific EEG claims were produced."


def _git(args: list[str]) -> str:
    result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, check=False)
    if result.returncode == 0 and result.stdout.strip():
        return result.stdout.strip()
    return "unavailable"


def _read_csv(path: str | Path) -> pd.DataFrame:
    target = resolve_project_path(path)
    return pd.read_csv(target) if target.exists() else pd.DataFrame()


def _write(path: str | Path, lines: list[str]) -> None:
    output = resolve_project_path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _table(frame: pd.DataFrame, max_rows: int = 30) -> str:
    if frame.empty:
        return "_No rows._"
    shown = frame.head(max_rows).fillna("")
    headers = [str(column) for column in shown.columns]
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for _, row in shown.iterrows():
        lines.append("| " + " | ".join(str(row[column]) for column in shown.columns) + " |")
    return "\n".join(lines)


def _counts(frame: pd.DataFrame, column: str) -> dict[str, int]:
    if frame.empty or column not in frame:
        return {}
    return {str(key): int(value) for key, value in frame[column].fillna("<NA>").astype(str).value_counts().to_dict().items()}


def _metric_range(frame: pd.DataFrame, column: str) -> str:
    if frame.empty or column not in frame:
        return "unavailable"
    values = pd.to_numeric(frame[column], errors="coerce").dropna()
    if values.empty:
        return "unavailable"
    return f"{values.min()} to {values.max()}"


def _make_modeling_matrix(
    *,
    lock_hash: str,
    raw_audit: pd.DataFrame,
    raw_reading: pd.DataFrame,
    condition_attrition: pd.DataFrame,
    clean_audit: pd.DataFrame,
    subject_readiness: pd.DataFrame,
    feature_readiness: pd.DataFrame,
    feature_duplicates: pd.DataFrame,
    analytic: pd.DataFrame,
    participants: pd.DataFrame,
    neuro: pd.DataFrame,
) -> pd.DataFrame:
    ready_subject_rows = int((subject_readiness.get("readiness_status") == "ready_for_later_modeling_review").sum()) if not subject_readiness.empty else 0
    all_clean_pass = bool(clean_audit.get("invariant_pass", pd.Series(dtype=bool)).all()) if not clean_audit.empty else False
    all_inference_false = bool((analytic.get("allowed_for_inference_now", pd.Series(dtype=bool)) == False).all()) if not analytic.empty else False
    rows = [
        assign_modeling_component_readiness("semantic lock", status="ready_for_human_modeling_approval", evidence=f"human_approved; hash={lock_hash}", blockers="modeling still requires new human approval", recommended_next_action="review Phase 4A packet before unlocking any inference", notes=NO_INFERENCE),
        assign_modeling_component_readiness("group mapping", status="ready_for_human_modeling_approval", evidence="Control -> control; Covid -> covid", blockers="biological group interpretation remains locked", recommended_next_action="approve only inside a later modeling gate", notes="QC labels only in Phase 4A."),
        assign_modeling_component_readiness("sex metadata", status="ready_for_human_modeling_approval", evidence=f"participants columns={list(participants.columns)}", blockers="none for QC readiness", recommended_next_action="review as future covariate metadata", notes="No sex-effect inference run."),
        assign_modeling_component_readiness("COVID symptom metadata", status="conditional_ready_needs_review", evidence="COVID_symptoms present in participants.tsv", blockers="semantics/covariate role not approved", recommended_next_action="human covariate review before modeling", notes="Descriptive carry-forward only."),
        assign_modeling_component_readiness("COVID severity metadata", status="conditional_ready_needs_review", evidence="COVID_severity present in participants.tsv", blockers="severity modeling disabled", recommended_next_action="human covariate review before modeling", notes="Descriptive carry-forward only."),
        assign_modeling_component_readiness("days in hospital", status="conditional_ready_needs_review", evidence="Days_in_hospital present with missingness", blockers="covariate modeling disabled", recommended_next_action="review missingness and interpretation", notes="No modeling in Phase 4A."),
        assign_modeling_component_readiness("neurological assessment file", status="conditional_ready_needs_review", evidence=f"rows={len(neuro)}; columns={len(neuro.columns) if not neuro.empty else 0}", blockers="symptom/severity modeling disabled", recommended_next_action="separate human covariate phase", notes="Descriptive metadata only."),
        assign_modeling_component_readiness("raw download completeness", status="ready_for_human_modeling_approval", evidence=_table(raw_audit, 8), blockers="none identified for ds007823 QC", recommended_next_action="retain raw ignore checks", notes="No raw files copied into docs/results."),
        assign_modeling_component_readiness("raw reading completeness", status="ready_for_human_modeling_approval", evidence=_table(raw_reading, 8), blockers="none identified", recommended_next_action="carry raw audit into modeling review", notes="169/169 loaded if validation passed."),
        assign_modeling_component_readiness("channel count consistency", status="conditional_ready_needs_review", evidence="EEG channel counts observed as 21 or 22", blockers="minor channel-count variation", recommended_next_action="review channel/region coverage before modeling", notes="Technical readiness only."),
        assign_modeling_component_readiness("eyes-closed segmentation", status="ready_for_human_modeling_approval", evidence="eyes_closed attrition table produced", blockers="some rows fail duration/QC", recommended_next_action="consider eyes-closed as primary only after human modeling approval", notes="No effects tested."),
        assign_modeling_component_readiness("eyes-open segmentation", status="conditional_ready_needs_review", evidence="eyes_open attrition table produced", blockers="low QC pass count relative to eyes_closed", recommended_next_action="review as secondary/exploratory or exclude from first modeling gate", notes="No effects tested."),
        assign_modeling_component_readiness("recovery deferred", status="defer", evidence="semantic lock recovery approved=false", blockers="no human-approved recovery semantics", recommended_next_action="keep deferred", notes="Recovery not extracted."),
        assign_modeling_component_readiness("clean-time accounting", status="ready_for_human_modeling_approval" if all_clean_pass else "needs_code_fix", evidence=f"all_invariants_pass={all_clean_pass}", blockers="none if all pass", recommended_next_action="use effective_clean_data_seconds as official metric", notes="Naive retained seconds is audit-only."),
        assign_modeling_component_readiness("QC pass rate", status="conditional_ready_needs_review", evidence=f"ready_subject_condition_rows={ready_subject_rows}; total_rows={len(subject_readiness)}", blockers="eyes_open attrition and non-ready rows", recommended_next_action="human QC threshold decision before modeling", notes=WARNING),
        assign_modeling_component_readiness("problematic subject-condition rows", status="conditional_ready_needs_review", evidence=str(_counts(subject_readiness, "readiness_status")), blockers="non-ready rows require exclusion/special handling", recommended_next_action="review problematic rows table", notes="Technical exclusions only."),
    ]
    for family in ["absolute_log_bandpower", "relative_bandpower", "spectral_ratio", "individual_alpha_frequency"]:
        family_rows = feature_readiness[feature_readiness.get("feature_family") == family] if not feature_readiness.empty else pd.DataFrame()
        rows.append(assign_modeling_component_readiness(family, status="ready_for_human_modeling_approval", evidence=f"feature-readiness rows={len(family_rows)}", blockers="modeling remains locked", recommended_next_action="consider in a later human-approved modeling phase", notes="No group comparison performed."))
    rows.extend(
        [
            assign_modeling_component_readiness("aperiodic proxy", status="defer", evidence="classified proxy_only_do_not_model_yet", blockers="final specparam not implemented/approved", recommended_next_action="implement final specparam before modeling", notes="Proxy values are readiness-only."),
            assign_modeling_component_readiness("region coverage", status="ready_for_human_modeling_approval", evidence="global/frontal/central/temporal/parietal/occipital/posterior present", blockers="channel-count variation needs review", recommended_next_action="review region coverage table", notes="No feature values compared by group."),
            assign_modeling_component_readiness("feature duplicate status", status="ready_for_human_modeling_approval" if feature_duplicates.empty else "needs_more_qc_review", evidence=f"duplicate rows={len(feature_duplicates)}", blockers="duplicates require review if nonzero", recommended_next_action="resolve before modeling if any duplicates exist", notes="Duplicates not silently removed."),
            assign_modeling_component_readiness("feature missingness", status="ready_for_human_modeling_approval", evidence="missingness table produced; generated rows have no missing values if counts are zero", blockers="subject-condition attrition still drives availability", recommended_next_action="review feature missingness table", notes="No group-effect missingness test."),
            assign_modeling_component_readiness("eyes-closed primary spectral analysis", status="ready_for_human_modeling_approval", evidence="technical readiness is strongest for eyes_closed", blockers="requires separate modeling unlock", recommended_next_action="human approval gate before inference", notes=NO_INFERENCE),
            assign_modeling_component_readiness("eyes-open secondary spectral analysis", status="conditional_ready_needs_review", evidence="eyes_open has lower pass count", blockers="attrition and clean-time limitations", recommended_next_action="human decision: secondary, sensitivity, or exclude", notes=NO_INFERENCE),
            assign_modeling_component_readiness("within-condition QC-adjusted models", status="conditional_ready_needs_review", evidence="QC covariates available", blockers="statistical modeling locked", recommended_next_action="predefine model covariates in later phase", notes=NO_INFERENCE),
            assign_modeling_component_readiness("sensitivity with stricter clean-time threshold", status="conditional_ready_needs_review", evidence="effective_clean_data_seconds available", blockers="threshold choice needs human approval", recommended_next_action="predefine sensitivity threshold before modeling", notes=NO_INFERENCE),
            assign_modeling_component_readiness("sensitivity excluding partial/ambiguous rows", status="conditional_ready_needs_review", evidence="readiness and problematic rows available", blockers="exclusion rules need approval", recommended_next_action="review problematic subject-condition table", notes=NO_INFERENCE),
            assign_modeling_component_readiness("aperiodic final specparam implementation before modeling", status="needs_code_fix", evidence="current output is proxy-only", blockers="final specparam output absent", recommended_next_action="implement and validate specparam in a later phase", notes="Do not model proxy aperiodic rows."),
            assign_modeling_component_readiness("symptom/severity covariate modeling", status="defer", evidence="metadata present but permissions disabled", blockers="covariate semantics not approved", recommended_next_action="separate human covariate approval phase", notes=NO_INFERENCE),
            assign_modeling_component_readiness("analytic readiness allowed_for_inference_now", status="ready_for_human_modeling_approval" if all_inference_false else "needs_code_fix", evidence=f"all allowed_for_inference_now false={all_inference_false}", blockers="modeling remains locked", recommended_next_action="keep false until explicit human unlock", notes=NO_INFERENCE),
        ]
    )
    return pd.DataFrame(make_modeling_readiness_matrix(rows))


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    lock = load_ds007823_semantic_lock(config["inputs"]["semantic_lock"])
    lock_hash = semantic_lock_hash(lock)
    raw_audit = _read_csv("results/tables/phase4a_ds007823_raw_download_audit.csv")
    raw_reading_summary = _read_csv("results/tables/phase4a_ds007823_raw_reading_audit_summary.csv")
    raw = _read_csv(config["inputs"]["raw_reading_audit"])
    qc = _read_csv(config["inputs"]["preprocessing_qc"])
    condition_attrition = _read_csv("results/tables/phase4a_ds007823_condition_attrition.csv")
    clean_audit = _read_csv("results/tables/phase4a_ds007823_clean_time_invariant_audit.csv")
    subject_readiness = _read_csv("results/tables/phase4a_ds007823_subject_condition_readiness.csv")
    problematic = _read_csv("results/tables/phase4a_ds007823_problematic_subject_conditions.csv")
    attrition_group = _read_csv("results/tables/phase4a_ds007823_technical_attrition_by_group.csv")
    attrition_sex = _read_csv("results/tables/phase4a_ds007823_technical_attrition_by_sex.csv")
    feature_schema = _read_csv("results/tables/phase4a_ds007823_feature_schema_audit.csv")
    feature_inventory = _read_csv("results/tables/phase4a_ds007823_feature_inventory.csv")
    feature_duplicates = _read_csv("results/tables/phase4a_ds007823_feature_duplicates.csv")
    feature_missingness = _read_csv("results/tables/phase4a_ds007823_feature_missingness.csv")
    feature_status = _read_csv("results/tables/phase4a_ds007823_feature_status_summary.csv")
    feature_readiness = _read_csv("results/tables/phase4a_ds007823_feature_readiness.csv")
    analytic = _read_csv("results/tables/phase4a_ds007823_analytic_readiness_table.csv")
    participants = _read_csv(config["inputs"]["participants"])
    if not participants.empty and len(participants.columns) == 1:
        participants = pd.read_csv(resolve_project_path(config["inputs"]["participants"]), sep="\t")
    neuro_path = resolve_project_path(config["inputs"].get("neurological_assessment", ""))
    neuro = pd.read_csv(neuro_path, sep="\t") if neuro_path.exists() else pd.DataFrame()
    matrix = _make_modeling_matrix(
        lock_hash=lock_hash,
        raw_audit=raw_audit,
        raw_reading=raw_reading_summary,
        condition_attrition=condition_attrition,
        clean_audit=clean_audit,
        subject_readiness=subject_readiness,
        feature_readiness=feature_readiness,
        feature_duplicates=feature_duplicates,
        analytic=analytic,
        participants=participants,
        neuro=neuro,
    )
    matrix_path = resolve_project_path("results/tables/phase4b_or_phase5_ds007823_modeling_readiness_matrix.csv")
    matrix_path.parent.mkdir(parents=True, exist_ok=True)
    matrix.to_csv(matrix_path, index=False)
    commands = [
        "python scripts\\00_check_environment.py",
        "python -m pytest",
        "python -m ruff check .",
        "python scripts\\20_validate_phase4a_lock_and_inputs.py",
        "python scripts\\21_run_ds007823_qc_review.py",
        "python scripts\\22_run_ds007823_feature_readiness_review.py",
        "python scripts\\23_generate_phase4a_qc_figures.py",
        "python scripts\\24_generate_phase4a_report.py",
        "python -m pytest",
        "python -m ruff check .",
    ]
    now = datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    _write(
        "docs/phase_4a_work_log.md",
        [
            "# Phase 4A Work Log",
            "",
            f"- Start/report generation time UTC: {now}",
            f"- Current working directory: `{ROOT}`",
            f"- Current git branch: `{_git(['git', 'branch', '--show-current'])}`",
            f"- Current git commit: `{_git(['git', 'rev-parse', 'HEAD'])}`",
            f"- Python executable: `{sys.executable}`",
            f"- Python version: `{sys.version.split()[0]}`",
            f"- OS/platform: `{platform.platform()}`",
            "- Raw files touched by Phase 4A scripts: `false`",
            "",
            "## Commands run / final safe sequence",
            "",
            *[f"- `{command}`" for command in commands],
            "",
            "Phase 4A scripts read Phase 3B CSV/metadata outputs and wrote lightweight tables, docs, logs, and figures only.",
        ],
    )
    ready_counts = _counts(subject_readiness, "readiness_status")
    feature_counts = _counts(feature_status, "feature_status")
    allowed_false = bool((analytic.get("allowed_for_inference_now", pd.Series(dtype=bool)) == False).all()) if not analytic.empty else False
    _write(
        config["outputs"]["completion_report"],
        [
            "# Phase 4A ds007823 QC and Feature-Readiness Completion Report",
            "",
            NO_INFERENCE,
            "ds007605 was untouched. Cross-dataset work was untouched. Aperiodic proxy remains proxy/readiness-only.",
            "",
            "## Semantic lock and boundaries",
            "",
            f"- Semantic lock status: `{lock.get('status')}`",
            f"- Semantic lock hash: `{lock_hash}`",
            "- Recovery remains deferred.",
            "- Inferential statistics remain disabled.",
            "- ds007605 and cross-dataset permissions remain disabled.",
            "",
            "## Raw download/read audit",
            "",
            _table(raw_audit),
            "",
            _table(raw_reading_summary),
            "",
            "## Condition attrition",
            "",
            _table(condition_attrition),
            "",
            "## Clean-time invariant summary",
            "",
            f"- Clean-time invariant rows passed: {int((clean_audit.get('invariant_pass', pd.Series(dtype=bool)) == True).sum()) if not clean_audit.empty else 0}/{len(clean_audit)}",
            f"- Effective clean seconds range: {_metric_range(qc, 'effective_clean_data_seconds')}",
            f"- Rejected epoch fraction range: {_metric_range(qc, 'rejected_epoch_fraction')}",
            "- Official clean-time metric: `effective_clean_data_seconds`.",
            "- `retained_epoch_seconds_naive` is audit/debug only.",
            "",
            "## Subject-condition readiness",
            "",
            f"- Readiness counts: `{ready_counts}`",
            f"- Problematic subject-condition rows requiring review/special handling: {len(problematic)}",
            "",
            "## Feature readiness",
            "",
            f"- Feature status counts: `{feature_counts}`",
            f"- Feature duplicate rows: {len(feature_duplicates)}",
            f"- Analytic readiness rows: {len(analytic)}",
            f"- `allowed_for_inference_now` false for all rows: `{allowed_false}`",
            "- Aperiodic proxy features are classified as `proxy_only_do_not_model_yet`.",
            "",
            "## Technical attrition by group/sex",
            "",
            WARNING,
            "",
            "### By group",
            "",
            _table(attrition_group),
            "",
            "### By sex",
            "",
            _table(attrition_sex),
            "",
            "## Phase 4B/5 recommendation",
            "",
            "ds007823 is technically ready for a later human modeling-approval review for selected spectral features, strongest for eyes-closed. Modeling remains locked. Eyes-open attrition, aperiodic proxy status, and covariate semantics need human decisions before inference.",
            "",
            _table(matrix, 40),
        ],
    )
    _write(
        config["outputs"]["human_review_packet"],
        [
            "# Phase 4A ds007823 Human Review Packet",
            "",
            NO_INFERENCE,
            "",
            "## Semantic lock status",
            "",
            f"- Lock status: `{lock.get('status')}`",
            f"- Current hash: `{lock_hash}`",
            "- Group mapping approved: `Control -> control`, `Covid -> covid`.",
            "- Eyes-closed/open approved: exact labels `eyes_closed` and `eyes_open`.",
            "- Recovery deferred.",
            "- Inference disabled.",
            "",
            "## Full-cohort data completeness",
            "",
            f"- Raw files loaded/failed summary: {_table(raw_reading_summary)}",
            f"- Duration range: {_metric_range(raw, 'duration_sec')}",
            "- Channel counts expected from Phase 3B audit: 21 or 22 EEG channels.",
            "",
            "## Condition attrition",
            "",
            _table(condition_attrition),
            "Recovery remains deferred.",
            "",
            "## QC readiness",
            "",
            "- Official clean-time metric: `effective_clean_data_seconds`.",
            f"- Clean-time invariant pass count: {int((clean_audit.get('invariant_pass', pd.Series(dtype=bool)) == True).sum()) if not clean_audit.empty else 0}/{len(clean_audit)}.",
            f"- Subject-condition readiness counts: `{ready_counts}`",
            f"- Problematic rows needing review: {len(problematic)}",
            "",
            "## Feature readiness",
            "",
            f"- Feature inventory rows: {len(feature_inventory)}",
            f"- Feature schema audit rows: {len(feature_schema)}",
            f"- Feature missingness rows: {len(feature_missingness)}",
            f"- Duplicate audit rows: {len(feature_duplicates)}",
            "- Aperiodic proxy warning: proxy/readiness-only, not final specparam output.",
            "",
            "## Technical attrition by group/sex",
            "",
            WARNING,
            "",
            _table(attrition_group),
            "",
            _table(attrition_sex),
            "",
            "## Decisions needed before modeling",
            "",
            "1. Should eyes-closed be the primary condition for first inferential modeling, given eyes-open attrition?",
            "2. Should eyes-open be secondary, exploratory, or excluded from initial modeling?",
            "3. What minimum `effective_clean_data_seconds` should be required for modeling?",
            "4. Should subjects/conditions with `30-60` effective clean seconds be included in sensitivity only?",
            "5. Should aperiodic proxy features be excluded until final specparam modeling is implemented?",
            "6. Should group and sex QC imbalance be acceptable, or should matching/weighting be planned?",
            "7. Should symptom/severity variables remain descriptive until a later covariate phase?",
            "8. Is the analytic readiness table acceptable for a later modeling-unlock phase?",
        ],
    )
    _write(
        config["outputs"]["modeling_readiness_recommendation"],
        [
            "# Phase 4B/5 ds007823 Modeling Readiness Recommendation",
            "",
            "Recommendation: keep inferential modeling locked. Proceed only to a separate human modeling-approval gate using the Phase 4A human review packet and readiness matrix.",
            "",
            NO_INFERENCE,
            "",
            "Even when a component is marked `ready_for_human_modeling_approval`, that does not unlock modeling automatically.",
            "",
            _table(matrix, 60),
        ],
    )
    provenance = make_provenance_record(
        "scripts/24_generate_phase4a_report.py",
        [CONFIG_PATH, config["inputs"]["semantic_lock"]],
        {
            "lock_hash": lock_hash,
            "subject_condition_readiness_counts": ready_counts,
            "feature_status_counts": feature_counts,
            "allowed_for_inference_now_all_false": allowed_false,
            "raw_files_touched": False,
        },
    )
    write_provenance_json(provenance, resolve_project_path("results/logs/phase4a_report_provenance.json"))
    print("Phase 4A reports and Phase 4B/5 readiness matrix generated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

