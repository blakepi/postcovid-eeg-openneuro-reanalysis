"""Generate final ds007823 Phase 3B post-approval report."""

# ruff: noqa: E501,I001,F401

from __future__ import annotations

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
from postcovid_eeg.ds007823_full_download import raw_gitignored_status  # noqa: E402
from postcovid_eeg.ds007823_semantics import (  # noqa: E402
    load_ds007823_semantic_lock,
    semantic_lock_hash,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def _read_csv(path: str | Path) -> pd.DataFrame:
    target = resolve_project_path(path)
    return pd.read_csv(target) if target.exists() else pd.DataFrame()


def _write(path: str | Path, lines: list[str]) -> None:
    output = resolve_project_path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _git(args: list[str]) -> str:
    result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, check=False)
    if result.returncode == 0 and result.stdout.strip():
        return result.stdout.strip()
    return "unavailable"


def _table(frame: pd.DataFrame, max_rows: int = 30) -> str:
    if frame.empty:
        return "_No rows._"
    shown = frame.head(max_rows).fillna("")
    headers = [str(column) for column in shown.columns]
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for _, row in shown.iterrows():
        lines.append("| " + " | ".join(str(row[column]) for column in shown.columns) + " |")
    return "\n".join(lines)


def _safe_range(frame: pd.DataFrame, column: str) -> str:
    values = pd.to_numeric(frame.get(column), errors="coerce").dropna()
    if values.empty:
        return "unavailable"
    return f"{values.min()} to {values.max()}"


def main() -> int:
    config = load_yaml(ROOT / "config" / "ds007823_full_preprocessing.yaml")
    lock = load_ds007823_semantic_lock()
    lock_hash = semantic_lock_hash(lock)
    manifest = _read_csv(config["outputs"]["full_raw_download_manifest"])
    raw = _read_csv(config["outputs"]["full_raw_reading_audit"])
    events = _read_csv(config["outputs"]["full_event_label_audit"])
    qc = _read_csv(config["outputs"]["full_preprocessing_qc"])
    clean = _read_csv(config["outputs"]["full_clean_time_audit"])
    features = _read_csv(config["outputs"]["full_feature_table_csv"])
    missing = _read_csv(config["outputs"]["full_feature_missingness"])
    readiness = _read_csv("results/tables/phase3b_ds007823_full_phase4_readiness_matrix.csv")
    group_attrition = _read_csv("results/tables/phase3b_ds007823_full_qc_attrition_by_group_technical.csv")
    sex_attrition = _read_csv("results/tables/phase3b_ds007823_full_qc_attrition_by_sex_technical.csv")
    condition_summary = events.groupby(["condition", "condition_support_status"]).size().reset_index(name="n") if not events.empty else pd.DataFrame()
    qc_summary = qc.groupby(["condition", "qc_status"]).size().reset_index(name="n") if not qc.empty else pd.DataFrame()
    feature_families = sorted(features["feature_family"].dropna().unique().tolist()) if not features.empty else []
    regions = sorted(features["region"].dropna().unique().tolist()) if not features.empty else []
    raw_like = manifest[manifest.get("raw_like", pd.Series(dtype=bool)).astype(bool)] if not manifest.empty else pd.DataFrame()
    primary = manifest[manifest.get("primary_raw_file", pd.Series(dtype=bool)).astype(bool)] if not manifest.empty else pd.DataFrame()
    total_size = pd.to_numeric(manifest.get("size_bytes"), errors="coerce").fillna(0).sum() if not manifest.empty else 0
    ds007605_rows = int(manifest.get("relative_path", pd.Series(dtype=str)).astype(str).str.contains("ds007605", case=False, na=False).sum()) if not manifest.empty else 0
    invariant_pass = bool(clean["invariant_pass"].all()) if not clean.empty and "invariant_pass" in clean else False
    now = datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    commands = [
        "python scripts\\00_check_environment.py",
        "python -m pytest",
        "python -m ruff check .",
        "python scripts\\12_validate_ds007823_semantic_lock.py",
        "python scripts\\13_plan_ds007823_full_download.py",
        "python scripts\\14_download_ds007823_full_raw.py --dry-run",
        "python scripts\\14_download_ds007823_full_raw.py --execute",
        "python scripts\\15_validate_ds007823_full_raw.py",
        "python scripts\\16_preprocess_ds007823_full.py",
        "python scripts\\17_extract_ds007823_full_features.py",
        "python scripts\\18_review_ds007823_full_qc_features.py",
        "python scripts\\19_generate_phase3b_ds007823_postapproval_report.py",
        "python -m pytest",
        "python -m ruff check .",
    ]
    _write(
        "docs/phase_3b_post_approval_work_log.md",
        [
            "# Phase 3B Post-Approval Work Log",
            "",
            f"- Update time UTC: {now}",
            f"- Working directory: `{ROOT}`",
            f"- Git branch: `{_git(['git', 'branch', '--show-current'])}`",
            f"- Git commit: `{_git(['git', 'rev-parse', 'HEAD'])}`",
            f"- Python executable: `{sys.executable}`",
            f"- Python version: `{sys.version.split()[0]}`",
            f"- OS/platform: `{platform.platform()}`",
            "",
            "## Commands run or intended sequence",
            "",
            *[f"- `{command}`" for command in commands],
        ],
    )
    _write(
        "docs/phase_3b_ds007823_postapproval_completion_report.md",
        [
            "# Phase 3B ds007823 Post-Approval Completion Report",
            "",
            "This report is technical only. No inferential statistics, group effects, or scientific EEG claims were produced.",
            "",
            "## Semantic lock",
            "",
            f"- Status: `{lock.get('status')}`",
            f"- Hash: `{lock_hash}`",
            f"- Approved by: `{lock.get('approved_by')}`",
            f"- Approval date: `{lock.get('approval_date')}`",
            "- Recovery remains deferred.",
            "- ds007605 processing remains disallowed.",
            "- Inferential statistics remain disallowed.",
            "",
            "## Environment and commands",
            "",
            f"- Python executable: `{sys.executable}`",
            f"- Python version: `{sys.version.split()[0]}`",
            f"- Platform: `{platform.platform()}`",
            "- Tests/lint status should be taken from the final command outputs in the Codex response.",
            "",
            "## Full raw download",
            "",
            f"- Manifest rows: {len(manifest)}",
            f"- Raw-like files: {len(raw_like)}",
            f"- Primary raw files: {len(primary)}",
            f"- Total manifest size GB: {total_size / 1024**3:.3f}",
            f"- ds007605 manifest/path rows: {ds007605_rows}",
            f"- Raw git ignored status: `{raw_gitignored_status()}`",
            "",
            "## Raw reading summary",
            "",
            f"- Loaded: {int(raw['load_success'].sum()) if not raw.empty else 0}",
            f"- Failed: {int((~raw['load_success']).sum()) if not raw.empty else 0}",
            f"- Sampling rates: {sorted(pd.to_numeric(raw.get('sfreq'), errors='coerce').dropna().unique().tolist()) if not raw.empty else []}",
            f"- EEG channel counts: {sorted(pd.to_numeric(raw.get('n_eeg_channels'), errors='coerce').dropna().unique().tolist()) if not raw.empty else []}",
            f"- Duration range sec: {_safe_range(raw, 'duration_sec')}",
            "",
            "## Condition support",
            "",
            _table(condition_summary),
            "",
            "Recovery was not extracted and remains deferred.",
            "",
            "## Preprocessing QC",
            "",
            _table(qc_summary),
            "",
            f"- Effective clean seconds range: {_safe_range(qc, 'effective_clean_data_seconds')}",
            f"- Rejected epoch fraction range: {_safe_range(qc, 'rejected_epoch_fraction')}",
            f"- Clean-time invariants passed: `{invariant_pass}`",
            "",
            "## Feature extraction",
            "",
            f"- Feature rows: {len(features)}",
            f"- Feature families: {feature_families}",
            f"- Regions: {regions}",
            "- Aperiodic values are marked as readiness/proxy outputs unless separately approved later.",
            "",
            "## Feature missingness",
            "",
            _table(missing),
            "",
            "## Technical attrition by group and sex",
            "",
            "All group/sex summaries are technical QC attrition summaries only; not biological or clinical comparisons.",
            "",
            _table(group_attrition),
            "",
            _table(sex_attrition),
            "",
            "## Phase 4 readiness",
            "",
            "Recommendation: Phase 4A full-cohort ds007823 QC and feature-readiness review only. Do not start inferential modeling without a separate human approval.",
            "",
            _table(readiness),
        ],
    )
    _write(
        "docs/phase_4_ds007823_qc_review_readiness_recommendation.md",
        [
            "# Phase 4 ds007823 QC Review Readiness Recommendation",
            "",
            "Recommendation: Phase 4A full-cohort ds007823 QC and feature-readiness review only.",
            "",
            "Do not proceed to inferential statistics until a separate human review approves statistical modeling after QC and missingness review.",
            "",
            _table(readiness),
        ],
    )
    readiness.to_csv(resolve_project_path("results/tables/phase4_ds007823_qc_review_readiness_matrix.csv"), index=False)
    provenance = make_provenance_record(
        "scripts/19_generate_phase3b_ds007823_postapproval_report.py",
        ["config/ds007823_full_preprocessing.yaml", "config/ds007823_semantic_lock.yaml"],
        {
            "semantic_lock_hash": lock_hash,
            "feature_rows": len(features),
            "raw_loaded": int(raw["load_success"].sum()) if not raw.empty else 0,
            "invariant_pass": invariant_pass,
        },
    )
    write_provenance_json(
        provenance,
        resolve_project_path("results/logs/phase3b_ds007823_postapproval_report_provenance.json"),
    )
    print("Phase 3B post-approval report generated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

