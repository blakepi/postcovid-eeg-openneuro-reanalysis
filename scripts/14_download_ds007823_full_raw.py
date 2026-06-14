"""Dry-run or execute exact-file ds007823 full raw download for Phase 3B."""

# ruff: noqa: E501,I001,F401

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_full_download import (  # noqa: E402
    audit_ds007823_raw_scope,
    execute_ds007823_full_download,
    plan_ds007823_full_download,
    raw_gitignored_status,
    write_ds007823_raw_manifest,
)
from postcovid_eeg.ds007823_semantics import load_ds007823_semantic_lock  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Write manifest without downloading.")
    parser.add_argument("--execute", action="store_true", help="Download exact approved files.")
    return parser.parse_args()


def _load_or_plan(config: dict, lock: dict) -> pd.DataFrame:
    plan_path = resolve_project_path("results/tables/phase3b_ds007823_full_download_file_plan.csv")
    if plan_path.exists():
        return pd.read_csv(plan_path)
    file_plan, _ = plan_ds007823_full_download(config, semantic_lock=lock)
    return file_plan


def main() -> int:
    args = parse_args()
    if args.dry_run == args.execute:
        raise SystemExit("Choose exactly one of --dry-run or --execute.")
    config = load_yaml(ROOT / "config" / "ds007823_full_preprocessing.yaml")
    lock = load_ds007823_semantic_lock()
    file_plan = _load_or_plan(config, lock)
    manifest = execute_ds007823_full_download(file_plan, execute=bool(args.execute))
    output = write_ds007823_raw_manifest(manifest, config["outputs"]["full_raw_download_manifest"])
    audit = audit_ds007823_raw_scope(
        manifest,
        max_total_raw_size_gb=float(config["download_safety"]["max_total_raw_size_gb"]),
    )
    raw_status = raw_gitignored_status()
    mode = "execute" if args.execute else "dry-run"
    report = resolve_project_path("docs/phase_3b_ds007823_full_raw_download_report.md")
    report.parent.mkdir(parents=True, exist_ok=True)
    downloaded_raw = int(manifest.loc[manifest["primary_raw_file"].astype(bool), "downloaded"].astype(bool).sum())
    report.write_text(
        "# Phase 3B ds007823 Full Raw Download Report\n\n"
        f"- Mode: {mode}\n"
        f"- Manifest: `{output}`\n"
        f"- Manifest rows: {len(manifest)}\n"
        f"- Primary raw files present/downloaded: {downloaded_raw}\n"
        f"- Planned/current total size GB: {audit['total_size_gb']:.3f}\n"
        f"- ds007605 rows: {audit['ds007605_rows']}\n"
        f"- Scope safe: {audit['scope_safe']}\n"
        f"- Git ignored status: `{raw_status}`\n"
        "\nNo ds007605 processing or inferential statistics were run.\n",
        encoding="utf-8",
    )
    provenance = make_provenance_record(
        "scripts/14_download_ds007823_full_raw.py",
        ["config/ds007823_full_preprocessing.yaml", "config/ds007823_semantic_lock.yaml"],
        {"mode": mode, "audit": audit, "raw_gitignored_status": raw_status},
    )
    write_provenance_json(
        provenance,
        resolve_project_path("results/logs/phase3b_ds007823_full_raw_download_provenance.json"),
    )
    print(f"Mode: {mode}")
    print(f"Manifest: {output}")
    print(f"Primary raw files present/downloaded: {downloaded_raw}")
    print(f"Scope safe: {audit['scope_safe']}")
    return 0 if audit["scope_safe"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

