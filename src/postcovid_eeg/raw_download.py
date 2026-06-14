"""Safety-gated raw-pilot download helpers for Phase 2."""

from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path

import pandas as pd

from postcovid_eeg.config import resolve_project_path
from postcovid_eeg.openneuro_access import (
    RAW_EEG_EXTENSIONS,
    is_raw_eeg_path,
    matches_metadata_allowlist,
    normalize_bids_path,
    query_openneuro_file_index,
)

TOP_LEVEL_METADATA = {
    "dataset_description.json",
    "participants.tsv",
    "participants.json",
    "README",
    "README.md",
    "CHANGES",
    "CHANGES.md",
}

PRIMARY_RAW_EXTENSIONS = (".vhdr", ".set", ".edf", ".bdf", ".fif", ".cdt")


def subject_from_path(path: str | Path) -> str | None:
    """Extract a BIDS subject folder from a path."""

    match = re.search(r"(?:^|/)(sub-[^/]+)(?:/|$)", normalize_bids_path(path))
    return match.group(1) if match else None


def _snapshot_tag_from_metadata_plan(dataset: str) -> str | None:
    plan = resolve_project_path(f"data/metadata/{dataset}/metadata_download_plan.json")
    if not plan.exists():
        return None
    try:
        payload = json.loads(plan.read_text(encoding="utf-8"))
    except Exception:
        return None
    snapshot_id = str(payload.get("snapshot_id", ""))
    if ":" in snapshot_id:
        return snapshot_id.rsplit(":", 1)[-1]
    return snapshot_id or None


def _is_required_selected_file(relative_path: str, selected_subjects: set[str]) -> bool:
    normalized = normalize_bids_path(relative_path)
    subject = subject_from_path(normalized)
    if subject is None:
        return normalized in TOP_LEVEL_METADATA
    if subject not in selected_subjects:
        return False
    if "/eeg/" not in f"/{normalized}":
        return matches_metadata_allowlist(normalized)
    return is_raw_eeg_path(normalized) or matches_metadata_allowlist(normalized)


def identify_required_raw_files_for_pilot(
    dataset: str,
    selected_subjects: list[str],
    raw_pilot_root: str | Path = "data/raw_pilot",
    snapshot: str | None = None,
) -> pd.DataFrame:
    """Build an exact-file raw-pilot download plan from the OpenNeuro file index."""

    selected = {str(subject) for subject in selected_subjects if str(subject).startswith("sub-")}
    if not selected:
        raise RuntimeError(f"{dataset}: no selected BIDS subject IDs were supplied.")

    index = query_openneuro_file_index(
        dataset, snapshot or _snapshot_tag_from_metadata_plan(dataset)
    )
    all_raw_subjects = {
        subject
        for record in index["files"]
        if is_raw_eeg_path(str(record["filename"]))
        for subject in [subject_from_path(str(record["filename"]))]
        if subject is not None
    }
    if all_raw_subjects and selected >= all_raw_subjects:
        raise RuntimeError(f"{dataset}: selected subjects would cover the full raw dataset.")

    rows = []
    root = resolve_project_path(raw_pilot_root) / dataset
    for record in index["files"]:
        relative_path = str(record["filename"])
        if not _is_required_selected_file(relative_path, selected):
            continue
        subject = subject_from_path(relative_path) or ""
        suffix = Path(relative_path).suffix.lower()
        raw_like = is_raw_eeg_path(relative_path)
        rows.append(
            {
                "dataset": dataset,
                "subject_id": subject,
                "relative_path": relative_path,
                "local_path": str(root / relative_path),
                "suffix": suffix,
                "size_bytes": int(record.get("size", 0)),
                "downloaded": False,
                "raw_like": raw_like,
                "required_for_reading": raw_like or matches_metadata_allowlist(relative_path),
                "download_method": "openneuro_file_index_exact_url",
                "source_url": list(record.get("urls", [""]))[0],
                "notes": "planned_selected_subject_file",
            }
        )

    frame = pd.DataFrame(rows)
    if frame.empty:
        raise RuntimeError(f"{dataset}: no selected-subject raw-pilot files were identified.")
    planned_subjects = set(frame.loc[frame["raw_like"], "subject_id"].dropna().astype(str))
    unselected = planned_subjects - selected
    if unselected:
        raise RuntimeError(f"{dataset}: plan includes unselected subjects: {sorted(unselected)}")
    if not frame["raw_like"].any():
        raise RuntimeError(f"{dataset}: no raw-like files were identified for selected subjects.")
    return frame.sort_values(["dataset", "subject_id", "relative_path"], kind="stable")


def enforce_download_cap(frame: pd.DataFrame, max_total_size_gb: float) -> None:
    """Raise when the planned selected-file download exceeds the configured cap."""

    total_size = float(frame["size_bytes"].sum()) if "size_bytes" in frame else 0.0
    if total_size > max_total_size_gb * 1024**3:
        raise RuntimeError(
            f"Planned raw-pilot download is {total_size / 1024**3:.2f} GB, "
            f"above cap {max_total_size_gb:.2f} GB."
        )


def download_raw_pilot_files(frame: pd.DataFrame, execute: bool = False) -> pd.DataFrame:
    """Execute an exact-file raw-pilot download, or return the dry-run frame."""

    updated = frame.copy()
    for index, row in updated.iterrows():
        target = Path(str(row["local_path"]))
        expected_size = int(row.get("size_bytes", 0))
        if not execute:
            updated.at[index, "downloaded"] = target.exists()
            updated.at[index, "notes"] = "dry_run_not_downloaded"
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and target.stat().st_size == expected_size:
            updated.at[index, "downloaded"] = True
            updated.at[index, "notes"] = "already_present_expected_size"
            continue
        source_url = str(row.get("source_url", ""))
        if not source_url:
            raise RuntimeError(f"No source URL for raw-pilot file: {row['relative_path']}")
        urllib.request.urlretrieve(source_url, target)
        updated.at[index, "downloaded"] = target.exists()
        updated.at[index, "size_bytes"] = target.stat().st_size if target.exists() else 0
        updated.at[index, "notes"] = "downloaded"
    return updated


def check_for_unexpected_raw_files(
    raw_pilot_root: str | Path,
    dataset_subjects: dict[str, set[str]],
) -> pd.DataFrame:
    """Return raw-like files under raw_pilot that do not belong to selected subjects."""

    root = resolve_project_path(raw_pilot_root)
    rows = []
    if not root.exists():
        return pd.DataFrame(columns=["dataset", "relative_path", "reason"])
    for path in sorted(root.rglob("*")):
        if not path.is_file() or not is_raw_eeg_path(path.name):
            continue
        relative = path.relative_to(root).as_posix()
        dataset = relative.split("/", 1)[0]
        subject = subject_from_path(relative)
        if subject not in dataset_subjects.get(dataset, set()):
            rows.append(
                {
                    "dataset": dataset,
                    "relative_path": relative,
                    "reason": "raw_file_for_unselected_or_unknown_subject",
                }
            )
    return pd.DataFrame(rows, columns=["dataset", "relative_path", "reason"])


def compute_raw_pilot_size(raw_pilot_root: str | Path = "data/raw_pilot") -> int:
    """Return total bytes currently present under the raw-pilot root."""

    root = resolve_project_path(raw_pilot_root)
    if not root.exists():
        return 0
    return sum(path.stat().st_size for path in root.rglob("*") if path.is_file())


def is_primary_raw_file(path: str | Path) -> bool:
    """Return True for raw files that should be opened directly by MNE."""

    return Path(path).suffix.lower() in PRIMARY_RAW_EXTENSIONS


def manifest_public_columns(frame: pd.DataFrame) -> pd.DataFrame:
    """Drop internal URL columns before writing public manifests."""

    columns = [
        "dataset",
        "subject_id",
        "relative_path",
        "local_path",
        "suffix",
        "size_bytes",
        "downloaded",
        "raw_like",
        "required_for_reading",
        "download_method",
        "notes",
    ]
    return frame[[column for column in columns if column in frame]]


def raw_extensions() -> tuple[str, ...]:
    """Expose raw-like extensions for tests and reports."""

    return RAW_EEG_EXTENSIONS
