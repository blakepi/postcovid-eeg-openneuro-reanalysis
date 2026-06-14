"""Generate Phase 3B blocked/completion and Phase 4 readiness reports."""

from __future__ import annotations

import importlib.util
import platform
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_full_download import (  # noqa: E402
    blocked_download_manifest,
    build_ds007823_full_subject_manifest,
    write_ds007823_raw_manifest,
)
from postcovid_eeg.ds007823_semantics import (  # noqa: E402
    load_ds007823_semantic_lock,
    semantic_lock_audit_row,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def _read_csv(path: str | Path, **kwargs: Any) -> pd.DataFrame:
    target = resolve_project_path(path)
    if not target.exists():
        return pd.DataFrame()
    return pd.read_csv(target, **kwargs)


def _write(path: str | Path, lines: list[str]) -> None:
    output = resolve_project_path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _table(frame: pd.DataFrame, max_rows: int = 40) -> str:
    if frame.empty:
        return "_No rows._"
    shown = frame.head(max_rows).fillna("")
    headers = [str(column) for column in shown.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in shown.iterrows():
        lines.append("| " + " | ".join(str(row[column]) for column in shown.columns) + " |")
    return "\n".join(lines)


def _git_value(args: list[str]) -> str:
    result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, check=False)
    if result.returncode == 0 and result.stdout.strip():
        return result.stdout.strip()
    return "unavailable"


def _optional_status() -> dict[str, bool]:
    packages = ["fooof", "specparam", "mne_connectivity", "autoreject", "mne_icalabel"]
    return {package: importlib.util.find_spec(package) is not None for package in packages}


def _status(lock: dict[str, Any]) -> str:
    return "blocked_pending_human_review" if lock.get("status") != "approved" else "approved"


def _condition_summary() -> pd.DataFrame:
    condition = _read_csv("results/tables/phase3a_ds007823_condition_segmentation_audit.csv")
    if condition.empty:
        return pd.DataFrame()
    return condition.groupby(["condition", "support_status"]).size().reset_index(name="n")


def _phase3a_summary() -> dict[str, Any]:
    selected = _read_csv("results/tables/phase3a_ds007823_selected_subjects.csv")
    raw = _read_csv("results/tables/phase3a_ds007823_raw_reading_audit.csv")
    qc = _read_csv("results/tables/phase3a_ds007823_preprocessing_qc.csv")
    features = _read_csv("results/tables/phase3a_ds007823_feature_table.csv")
    return {
        "selected_subjects": int(selected["subject_id"].nunique()) if not selected.empty else 0,
        "group_counts": selected.get("group_original", pd.Series(dtype=str))
        .value_counts(dropna=False)
        .to_dict(),
        "sex_counts": selected.get("sex", pd.Series(dtype=str))
        .value_counts(dropna=False)
        .to_dict(),
        "loaded_raw": int((raw.get("load_status") == "loaded").sum()) if not raw.empty else 0,
        "raw_duration_min": float(pd.to_numeric(raw.get("duration_sec"), errors="coerce").min())
        if not raw.empty
        else None,
        "raw_duration_max": float(pd.to_numeric(raw.get("duration_sec"), errors="coerce").max())
        if not raw.empty
        else None,
        "sfreqs": sorted(
            pd.to_numeric(raw.get("sampling_frequency"), errors="coerce")
            .dropna()
            .unique()
            .tolist()
        )
        if not raw.empty
        else [],
        "eeg_channels": sorted(
            pd.to_numeric(raw.get("n_eeg_channels"), errors="coerce")
            .dropna()
            .unique()
            .tolist()
        )
        if not raw.empty
        else [],
        "feature_rows": int(len(features)),
        "computed_features": int((features.get("feature_status") == "computed").sum())
        if not features.empty
        else 0,
        "phase3a_qc_rows": int(len(qc)),
    }


def _write_subject_manifest(config: dict[str, Any]) -> pd.DataFrame:
    try:
        subjects = build_ds007823_full_subject_manifest()
    except Exception as exc:
        subjects = pd.DataFrame(
            [
                {
                    "dataset": "ds007823",
                    "subject_id": "",
                    "manifest_status": "failed",
                    "notes": str(exc),
                }
            ]
        )
    output = resolve_project_path(config["outputs"]["full_subject_manifest"])
    output.parent.mkdir(parents=True, exist_ok=True)
    subjects.to_csv(output, index=False)
    return subjects


def _write_clean_seconds_audit() -> pd.DataFrame:
    qc = _read_csv("results/tables/phase3a_ds007823_preprocessing_qc.csv")
    raw = _read_csv("results/tables/phase3a_ds007823_raw_reading_audit.csv")
    if qc.empty:
        audit = pd.DataFrame(
            [
                {
                    "dataset": "ds007823",
                    "audit_status": "missing_phase3a_qc",
                    "notes": "Phase 3A QC table not available.",
                }
            ]
        )
    else:
        max_raw = (
            pd.to_numeric(raw.get("duration_sec"), errors="coerce").max()
            if not raw.empty
            else pd.NA
        )
        rows = []
        for condition, group in qc.groupby("condition", dropna=False):
            clean = pd.to_numeric(group["clean_data_seconds"], errors="coerce")
            duration = pd.to_numeric(group["condition_duration_sec"], errors="coerce")
            rows.append(
                {
                    "dataset": "ds007823",
                    "condition": condition,
                    "phase3a_metric": "clean_data_seconds",
                    "phase3b_required_metric": "effective_clean_data_seconds",
                    "median_phase3a_clean_seconds": float(clean.median()),
                    "max_phase3a_clean_seconds": float(clean.max()),
                    "max_condition_duration_sec": float(duration.max()),
                    "max_raw_duration_sec": float(max_raw),
                    "phase3a_overlap_double_count_risk": bool(clean.max() > duration.max() + 1),
                    "phase3b_status": "code_fix_added_pending_full_processing",
                    "notes": (
                        "Phase 3B must use unique retained time coverage, "
                        "not epoch-count seconds."
                    ),
                }
            )
        audit = pd.DataFrame(rows)
    output = resolve_project_path("results/tables/phase3b_ds007823_clean_seconds_audit.csv")
    output.parent.mkdir(parents=True, exist_ok=True)
    audit.to_csv(output, index=False)
    return audit


def _phase4_matrix(lock: dict[str, Any]) -> pd.DataFrame:
    blocked = lock.get("status") != "approved"
    rows = [
        (
            "semantic lock",
            "needs_human_review" if blocked else "ready_for_phase4",
            lock.get("status"),
        ),
        (
            "group label mapping",
            "needs_human_review" if blocked else "conditional_ready",
            "Control/Covid mapping present",
        ),
        (
            "eyes-closed segmentation",
            "needs_human_review" if blocked else "conditional_ready",
            "Phase 3A supported=28/32",
        ),
        (
            "eyes-open segmentation",
            "needs_human_review" if blocked else "conditional_ready",
            "Phase 3A supported=30/32",
        ),
        ("recovery segment", "defer", "Recovery remains deferred unless explicitly approved."),
        ("raw reading", "conditional_ready", "Phase 3A loaded=32/32; full cohort not run."),
        ("channel consistency", "conditional_ready", "Phase 3A observed 21 or 22 EEG channels."),
        (
            "preprocessing QC",
            "needs_human_review" if blocked else "needs_qc_review",
            "Full Phase 3B QC not run.",
        ),
        (
            "corrected clean-seconds metric",
            "needs_qc_review",
            "Code utility added; full cohort not run.",
        ),
        ("bandpower features", "conditional_ready", "Phase 3A readiness only; full table blocked."),
        (
            "spectral-ratio features",
            "conditional_ready",
            "Phase 3A readiness only; full table blocked.",
        ),
        ("IAF features", "conditional_ready", "Phase 3A readiness only; full table blocked."),
        ("specparam/aperiodic features", "conditional_ready", "Proxy/optional status only."),
        ("QC attrition by group/sex", "needs_qc_review", "Allowed as technical QC only."),
        ("missing age covariate", "not_supported", "Age absent from ds007823 metadata."),
        ("symptom/severity covariates", "needs_human_review", "Candidate columns require review."),
        (
            "Phase 4 model readiness",
            "needs_human_review" if blocked else "conditional_ready",
            "Do not start Phase 4 in Phase 3B.",
        ),
    ]
    return pd.DataFrame(
        [
            {
                "component": component,
                "phase4_status": status,
                "evidence": evidence,
                "blockers": (
                    "Semantic lock pending." if blocked and "human_review" in status else ""
                ),
                "recommended_phase4_action": "Do not proceed until semantic approval is encoded.",
                "notes": "No inferential statistics or scientific EEG claims were produced.",
            }
            for component, status, evidence in rows
        ]
    )


def _write_reports(lock: dict[str, Any], config: dict[str, Any]) -> None:
    now = datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    venv_active = Path(sys.executable).as_posix().lower().endswith(
        "postcovid-eeg-py311/scripts/python.exe"
    )
    phase3a = _phase3a_summary()
    condition_summary = _condition_summary()
    subject_manifest = _write_subject_manifest(config)
    audit_row = pd.DataFrame([semantic_lock_audit_row(lock)])
    audit_row.to_csv(
        resolve_project_path("results/tables/phase3b_ds007823_semantic_lock_audit.csv"),
        index=False,
    )
    blocked_manifest = blocked_download_manifest("Semantic lock pending; no full raw download run.")
    write_ds007823_raw_manifest(blocked_manifest, config["outputs"]["raw_download_manifest"])
    clean_audit = _write_clean_seconds_audit()
    matrix = _phase4_matrix(lock)
    matrix.to_csv(resolve_project_path(config["outputs"]["phase4_readiness_matrix"]), index=False)

    _write(
        "docs/phase_3b_work_log.md",
        [
            "# Phase 3B Work Log",
            "",
            f"- Start/update time UTC: {now}",
            f"- Working directory: `{ROOT}`",
            f"- Current git branch: `{_git_value(['git', 'branch', '--show-current'])}`",
            f"- Current git commit: `{_git_value(['git', 'rev-parse', 'HEAD'])}`",
            f"- Python executable: `{sys.executable}`",
            f"- Python version: `{sys.version.split()[0]}`",
            f"- OS/platform: `{platform.platform()}`",
            f"- External uv venv active: `{venv_active}`",
            "",
            "## Commands recorded",
            "",
            "- `git checkout -b phase3b-ds007823-full-preprocessing`",
            "- `python scripts/00_check_environment.py`",
            "- `python scripts/12_validate_ds007823_semantic_lock.py`",
            "- `python scripts/18_generate_phase3b_report.py`",
            "",
            "Full-cohort download, preprocessing, and feature extraction were not run because "
            "the semantic lock is pending human review.",
        ],
    )
    _write(
        "docs/phase_3b_environment_status.md",
        [
            "# Phase 3B Environment Status",
            "",
            f"- Python executable: `{sys.executable}`",
            f"- Python version: `{sys.version.split()[0]}`",
            f"- Platform: `{platform.platform()}`",
            f"- Optional package status: `{_optional_status()}`",
            "- Core environment check passed before Phase 3B report generation.",
            "- Optional package issues do not block classical feature extraction.",
        ],
    )
    _write(
        "docs/phase_3b_raw_download_plan.md",
        [
            "# Phase 3B ds007823 Raw Download Plan",
            "",
            f"Status: `{_status(lock)}`.",
            "",
            "No full ds007823 raw download was executed. The semantic lock keeps "
            "`allow_full_ds007823_raw_download: false` pending human review.",
            "",
            f"- Expected ds007823 participants from metadata: {len(subject_manifest)}",
            "- Planned dataset scope: ds007823 only",
            "- Newly downloaded ds007605 files: 0",
            "- Raw files remain ignored by `.gitignore`.",
        ],
    )
    _write(
        "results/reports/phase3b_ds007823_raw_reading_report.md",
        [
            "# Phase 3B ds007823 Raw Reading Report",
            "",
            "Full-cohort raw reading was not run because the semantic lock is pending.",
            "",
            f"- Phase 3A loaded raw files: {phase3a['loaded_raw']}/32",
            f"- Phase 3A sampling rates: {phase3a['sfreqs']}",
            f"- Phase 3A EEG channel counts: {phase3a['eeg_channels']}",
            (
                f"- Phase 3A duration range: {phase3a['raw_duration_min']} "
                f"to {phase3a['raw_duration_max']} sec"
            ),
        ],
    )
    _write(
        "results/reports/phase3b_ds007823_qc_report.md",
        [
            "# Phase 3B ds007823 QC Report",
            "",
            "Technical QC attrition only; not a biological or clinical comparison.",
            "",
            "Full-cohort preprocessing QC is blocked pending semantic-lock approval.",
            "",
            "## Clean-seconds audit",
            "",
            _table(clean_audit),
        ],
    )
    _write(
        "results/reports/phase3b_ds007823_feature_readiness_report.md",
        [
            "# Phase 3B ds007823 Feature Readiness Report",
            "",
            "Feature extraction is blocked pending semantic-lock approval.",
            "",
            f"- Phase 3A feature rows: {phase3a['feature_rows']}",
            f"- Phase 3A computed rows: {phase3a['computed_features']}",
            "- Phase 3B feature table was not generated for the full cohort.",
            "- No inferential statistics or scientific EEG claims were produced.",
        ],
    )
    _write(
        "docs/phase_3b_completion_report.md",
        [
            "# Phase 3B Completion Report",
            "",
            "Status: blocked pending human-reviewed ds007823 semantic lock.",
            "",
            "Phase 3B did not run full-cohort ds007823 raw download, preprocessing, "
            "or feature extraction. This is intentional: the Phase 3A packet and "
            "readiness recommendation require human approval before full processing.",
            "",
            "## Semantic lock",
            "",
            _table(audit_row),
            "",
            "## Phase 3A evidence inspected",
            "",
            f"- Selected subjects: {phase3a['selected_subjects']}",
            f"- Group counts: {phase3a['group_counts']}",
            f"- Sex counts: {phase3a['sex_counts']}",
            f"- Raw loaded: {phase3a['loaded_raw']}/32",
            f"- Sampling rates: {phase3a['sfreqs']}",
            f"- EEG channel counts: {phase3a['eeg_channels']}",
            (
                f"- Raw duration range: {phase3a['raw_duration_min']} "
                f"to {phase3a['raw_duration_max']} sec"
            ),
            "",
            "## Condition support from Phase 3A",
            "",
            _table(condition_summary),
            "",
            "## Clean-seconds correction",
            "",
            "A dedicated `effective_clean_data_seconds` utility was added. It merges "
            "overlapping retained epoch intervals and clips them to condition boundaries. "
            "The old overlapped epoch-count seconds are retained only as "
            "`retained_epoch_seconds_naive`.",
            "",
            _table(clean_audit),
            "",
            "## Phase 4 readiness",
            "",
            "Do not proceed to Phase 4 until human review approves group and condition "
            "semantics and Phase 3B full-cohort QC/features have actually run.",
        ],
    )
    _write(
        "docs/phase_4_ds007823_readiness_recommendation.md",
        [
            "# Phase 4 ds007823 Readiness Recommendation",
            "",
            "Recommendation: do not proceed to Phase 4 yet.",
            "",
            "The ds007823 semantic lock is pending human review, full-cohort Phase 3B "
            "processing has not run, and no inferential statistics should start.",
            "",
            _table(matrix),
        ],
    )
    _write(
        "docs/phase_checklists/phase_3b_checklist.md",
        [
            "# Phase 3B Checklist",
            "",
            "- [x] Inspect Phase 3A outputs.",
            "- [x] Add semantic-lock config.",
            "- [x] Add semantic-lock validation code.",
            "- [x] Add corrected clean-time accounting utility.",
            "- [x] Block full processing while semantic lock is pending.",
            "- [x] Generate blocked Phase 3B reports.",
            "- [ ] Human reviewer approves group semantics.",
            "- [ ] Human reviewer approves eyes-closed labels.",
            "- [ ] Human reviewer approves eyes-open labels.",
            "- [ ] Full ds007823 raw download dry-run.",
            "- [ ] Full ds007823 raw download execute.",
            "- [ ] Full ds007823 raw reading validation.",
            "- [ ] Full ds007823 preprocessing QC.",
            "- [ ] Full ds007823 feature table.",
            "- [ ] Phase 4 feature freeze.",
        ],
    )


def main() -> int:
    config = load_yaml(ROOT / "config" / "ds007823_full_preprocessing.yaml")
    lock = load_ds007823_semantic_lock()
    _write_reports(lock, config)
    provenance = make_provenance_record(
        "scripts/18_generate_phase3b_report.py",
        ["config/ds007823_full_preprocessing.yaml", "config/ds007823_semantic_lock.yaml"],
        {"semantic_lock_status": str(lock.get("status")), "phase3b_status": _status(lock)},
    )
    write_provenance_json(
        provenance,
        resolve_project_path("results/logs/phase3b_environment_provenance.json"),
    )
    print("Phase 3B report package generated.")
    if lock.get("status") != "approved":
        print("Phase 3B is blocked pending human semantic review.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
