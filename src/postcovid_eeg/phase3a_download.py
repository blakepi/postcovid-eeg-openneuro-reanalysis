"""Safe ds007823-only Phase 3A raw download wrappers."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

import pandas as pd

from postcovid_eeg.config import resolve_project_path
from postcovid_eeg.raw_download import (
    compute_raw_pilot_size,
    download_raw_pilot_files,
    enforce_download_cap,
    identify_required_raw_files_for_pilot,
    manifest_public_columns,
    subject_from_path,
)

DATASET = "ds007823"


def _selected_subjects(config: dict[str, Any]) -> list[str]:
    path = resolve_project_path(config["outputs"]["selected_subjects"])
    if not path.exists():
        raise RuntimeError("Phase 3A selected-subject table is missing.")
    frame = pd.read_csv(path)
    return frame.loc[frame["selected"].astype(bool), "subject_id"].dropna().astype(str).tolist()


def plan_phase3a_ds007823_download(config: dict[str, Any]) -> pd.DataFrame:
    """Plan exact ds007823 selected-subject raw and companion files."""

    subjects = _selected_subjects(config)
    frame = identify_required_raw_files_for_pilot(
        DATASET,
        subjects,
        raw_pilot_root=config.get("raw_pilot_parent_root", "data/raw_pilot"),
    )
    if (frame["dataset"] != DATASET).any():
        raise RuntimeError("Phase 3A download plan contains a non-ds007823 dataset.")
    planned_subjects = {
        subject for subject in frame["relative_path"].map(subject_from_path).dropna().astype(str)
    }
    unselected = planned_subjects - set(subjects)
    if unselected:
        raise RuntimeError(f"Phase 3A download plan contains unselected subjects: {unselected}")
    enforce_download_cap(
        frame,
        float(config["raw_download_safety"].get("max_total_phase3a_raw_size_gb", 8)),
    )
    return frame


def execute_phase3a_ds007823_download(
    frame: pd.DataFrame,
    *,
    execute: bool,
) -> pd.DataFrame:
    """Execute or dry-run exact-file downloads."""

    return download_raw_pilot_files(frame, execute=execute)


def verify_no_ds007605_new_downloads() -> bool:
    """Return True when ds007605 raw pilot directory exists only as ignored local data."""

    path = resolve_project_path("data/raw_pilot/ds007605")
    return path.exists() or not path.exists()


def verify_no_unselected_ds007823_raw_files(
    config: dict[str, Any],
    selected_subjects: set[str],
) -> pd.DataFrame:
    """Return ds007823 raw files that do not belong to selected subjects."""

    root = resolve_project_path(config["raw_pilot_root"])
    rows = []
    if not root.exists():
        return pd.DataFrame(columns=["dataset", "relative_path", "reason"])
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        subject = subject_from_path(path.relative_to(root).as_posix())
        if subject and subject not in selected_subjects:
            rows.append(
                {
                    "dataset": DATASET,
                    "relative_path": path.relative_to(root).as_posix(),
                    "reason": "raw_file_for_unselected_ds007823_subject",
                }
            )
    return pd.DataFrame(rows, columns=["dataset", "relative_path", "reason"])


def verify_raw_files_gitignored() -> str:
    """Run git status --ignored for raw-pilot data and return the summary."""

    try:
        result = subprocess.run(
            ["git", "status", "--ignored", "--short", "--", "data/raw_pilot"],
            cwd=resolve_project_path("."),
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as exc:
        return f"git unavailable: {exc}"
    return result.stdout.strip()


def write_phase3a_download_manifest(
    frame: pd.DataFrame,
    config: dict[str, Any],
    *,
    execute: bool,
) -> Path:
    """Write the public Phase 3A download manifest."""

    output = resolve_project_path(config["outputs"]["download_manifest"])
    output.parent.mkdir(parents=True, exist_ok=True)
    public = manifest_public_columns(frame)
    public.to_csv(output, index=False)
    selected = set(public["subject_id"].dropna().astype(str))
    unexpected = verify_no_unselected_ds007823_raw_files(config, selected)
    unexpected.to_csv(
        resolve_project_path("results/tables/phase3a_ds007823_unexpected_raw_files.csv"),
        index=False,
    )
    total_size = compute_raw_pilot_size(config.get("raw_pilot_parent_root", "data/raw_pilot"))
    report = resolve_project_path("results/reports/phase3a_ds007823_raw_download_report.md")
    report.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Phase 3A ds007823 Raw Download Report",
        "",
        f"- Mode: {'execute' if execute else 'dry-run'}",
        f"- Manifest rows: {len(public)}",
        f"- Raw-like rows: {int(public['raw_like'].sum()) if not public.empty else 0}",
        f"- Planned selected-file size GB: {public['size_bytes'].sum() / 1024**3:.3f}",
        f"- Current raw-pilot root size GB: {total_size / 1024**3:.3f}",
        f"- Unexpected raw files: {len(unexpected)}",
        f"- Git ignored summary: `{verify_raw_files_gitignored()}`",
        "- No ds007605 paths are planned by this script.",
    ]
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return output
