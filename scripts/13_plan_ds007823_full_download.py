"""Plan exact-file ds007823 full-cohort raw download for Phase 3B."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_full_download import (  # noqa: E402
    audit_ds007823_raw_scope,
    build_ds007823_full_subject_manifest,
    plan_ds007823_full_download,
    write_table,
)
from postcovid_eeg.ds007823_semantics import load_ds007823_semantic_lock  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def main() -> int:
    config = load_yaml(ROOT / "config" / "ds007823_full_preprocessing.yaml")
    lock = load_ds007823_semantic_lock()
    file_plan, subject_plan = plan_ds007823_full_download(config, semantic_lock=lock)
    subjects = build_ds007823_full_subject_manifest(semantic_lock=lock)
    file_plan_path = write_table(
        file_plan,
        "results/tables/phase3b_ds007823_full_download_file_plan.csv",
    )
    subject_plan_path = write_table(subject_plan, config["outputs"]["full_download_plan"])
    subject_manifest_path = write_table(subjects, config["outputs"]["full_subject_manifest"])
    audit = audit_ds007823_raw_scope(
        file_plan,
        max_total_raw_size_gb=float(config["download_safety"]["max_total_raw_size_gb"]),
    )
    report = resolve_project_path("docs/phase_3b_ds007823_full_raw_download_plan.md")
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(
        "# Phase 3B ds007823 Full Raw Download Plan\n\n"
        f"- Subject plan: `{subject_plan_path}`\n"
        f"- File plan: `{file_plan_path}`\n"
        f"- Subject manifest: `{subject_manifest_path}`\n"
        f"- Subjects: {subjects['subject_id'].nunique()}\n"
        f"- Primary raw files: {audit['primary_raw_files']}\n"
        f"- Raw-like files: {audit['raw_like_files']}\n"
        f"- Planned total size GB: {audit['total_size_gb']:.3f}\n"
        f"- ds007605 rows: {audit['ds007605_rows']}\n"
        f"- Scope safe: {audit['scope_safe']}\n"
        "\nNo ds007605 files are planned. No inferential statistics are run.\n",
        encoding="utf-8",
    )
    provenance = make_provenance_record(
        "scripts/13_plan_ds007823_full_download.py",
        ["config/ds007823_full_preprocessing.yaml", "config/ds007823_semantic_lock.yaml"],
        {"audit": audit, "subject_rows": len(subject_plan), "file_rows": len(file_plan)},
    )
    write_provenance_json(
        provenance,
        resolve_project_path("results/logs/phase3b_ds007823_full_raw_download_plan_provenance.json"),
    )
    print(f"Planned subjects: {subjects['subject_id'].nunique()}")
    print(f"Primary raw files: {audit['primary_raw_files']}")
    print(f"Planned total GB: {audit['total_size_gb']:.3f}")
    print(f"Scope safe: {audit['scope_safe']}")
    return 0 if audit["scope_safe"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
