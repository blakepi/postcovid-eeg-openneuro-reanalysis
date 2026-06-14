"""Safe ds007823-only full-cohort download planning for Phase 3B."""

# ruff: noqa: E501,I001,F401

from __future__ import annotations

import json
import shutil
import subprocess
import urllib.request
from pathlib import Path
from typing import Any

import pandas as pd

from postcovid_eeg.config import resolve_project_path
from postcovid_eeg.ds007823_semantics import (
    SemanticLockError,
    check_phase3b_permissions,
    map_ds007823_group_labels,
)
from postcovid_eeg.openneuro_access import (
    is_raw_eeg_path,
    matches_metadata_allowlist,
    query_openneuro_file_index,
)
from postcovid_eeg.raw_download import is_primary_raw_file, subject_from_path

DATASET = "ds007823"
TOP_LEVEL_KEEP = {"dataset_description.json", "participants.tsv", "participants.json", "README", "CHANGES"}


def _snapshot_tag_from_metadata_plan(dataset: str = DATASET) -> str | None:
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


def build_ds007823_full_subject_manifest(
    participants_path: str | Path = "data/metadata/ds007823/participants.tsv",
    *,
    semantic_lock: dict[str, Any] | None = None,
) -> pd.DataFrame:
    """Build the ds007823 subject manifest from local participants metadata."""

    path = resolve_project_path(participants_path)
    if not path.exists():
        raise FileNotFoundError(f"Missing ds007823 participants file: {path}")
    participants = pd.read_csv(path, sep="\t", dtype="string")
    if "participant_id" not in participants:
        raise ValueError("ds007823 participants.tsv must include participant_id.")
    frame = participants.rename(columns={"participant_id": "subject_id", "group": "group_original"})
    frame.insert(0, "dataset", DATASET)
    if semantic_lock is not None and "group_original" in frame:
        mapped = map_ds007823_group_labels(frame["group_original"], semantic_lock)
        frame["group_harmonized"] = mapped["group_harmonized"].values
    elif "group_original" in frame:
        frame["group_harmonized"] = frame["group_original"]
    return frame.sort_values("subject_id", kind="stable").reset_index(drop=True)


def _include_full_file(relative_path: str, selected_subjects: set[str]) -> bool:
    normalized = relative_path.replace("\\", "/")
    subject = subject_from_path(normalized)
    if subject is None:
        return normalized in TOP_LEVEL_KEEP or normalized.startswith("phenotype/")
    if subject not in selected_subjects:
        return False
    if "/eeg/" not in f"/{normalized}":
        return matches_metadata_allowlist(normalized)
    return is_raw_eeg_path(normalized) or matches_metadata_allowlist(normalized)


def _sidecar_summary(subject_rows: pd.DataFrame) -> str:
    sidecars = subject_rows.loc[~subject_rows["raw_like"], "relative_path"].astype(str).tolist()
    return ";".join(sidecars)


def plan_ds007823_full_download(
    config: dict[str, Any],
    *,
    semantic_lock: dict[str, Any],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Plan exact ds007823 full-cohort raw and sidecar downloads."""

    check_phase3b_permissions(semantic_lock, "raw_download")
    subjects = build_ds007823_full_subject_manifest(semantic_lock=semantic_lock)
    selected = set(subjects["subject_id"].astype(str))
    index = query_openneuro_file_index(DATASET, _snapshot_tag_from_metadata_plan(DATASET))
    root = resolve_project_path(config["paths"].get("raw_root", "data/raw/ds007823"))
    pilot_root = resolve_project_path(config["paths"].get("raw_pilot_root", "data/raw_pilot/ds007823"))
    rows: list[dict[str, Any]] = []
    for record in index["files"]:
        relative_path = str(record["filename"])
        if not _include_full_file(relative_path, selected):
            continue
        subject_id = subject_from_path(relative_path) or ""
        local_path = root / relative_path
        pilot_path = pilot_root / relative_path
        raw_like = is_raw_eeg_path(relative_path)
        rows.append(
            {
                "dataset": DATASET,
                "subject_id": subject_id,
                "relative_path": relative_path,
                "local_path": str(local_path),
                "pilot_reuse_path": str(pilot_path) if pilot_path.exists() else "",
                "suffix": Path(relative_path).suffix.lower(),
                "size_bytes": int(record.get("size", 0)),
                "downloaded": local_path.exists(),
                "raw_like": raw_like,
                "primary_raw_file": is_primary_raw_file(relative_path),
                "required_for_reading": raw_like or matches_metadata_allowlist(relative_path),
                "download_method": "openneuro_file_index_exact_url",
                "source_url": list(record.get("urls", [""]))[0],
                "notes": "planned_full_ds007823_file",
            }
        )
    file_plan = pd.DataFrame(rows).sort_values(["subject_id", "relative_path"], kind="stable")
    if file_plan.empty:
        raise RuntimeError("No ds007823 files were identified for full download.")
    if (file_plan["dataset"] != DATASET).any():
        raise RuntimeError("Download plan includes a non-ds007823 dataset.")
    if file_plan["relative_path"].astype(str).str.contains("ds007605", case=False).any():
        raise RuntimeError("Download plan contains ds007605 path leakage.")
    raw_subjects = set(file_plan.loc[file_plan["primary_raw_file"], "subject_id"].astype(str))
    missing_raw = selected - raw_subjects
    if missing_raw:
        raise RuntimeError(f"Missing primary raw file plan for subjects: {sorted(missing_raw)[:10]}")
    safety = config.get("download_safety", {})
    audit = audit_ds007823_raw_scope(
        file_plan,
        max_total_raw_size_gb=float(safety.get("max_total_raw_size_gb", 5)),
    )
    if not audit["scope_safe"]:
        raise RuntimeError(f"Unsafe ds007823 raw download plan: {audit}")

    subject_lookup = subjects.set_index("subject_id", drop=False)
    summary_rows = []
    for subject_id, group in file_plan.groupby("subject_id", dropna=False):
        if not subject_id:
            continue
        raw_rows = group[group["primary_raw_file"]]
        subject = subject_lookup.loc[str(subject_id)]
        for _, raw in raw_rows.iterrows():
            summary_rows.append(
                {
                    "dataset": DATASET,
                    "subject_id": subject_id,
                    "group_original": subject.get("group_original", ""),
                    "group_harmonized": subject.get("group_harmonized", ""),
                    "sex": subject.get("sex", ""),
                    "raw_file_relative_path": raw["relative_path"],
                    "sidecar_paths": _sidecar_summary(group),
                    "estimated_size_bytes": int(group["size_bytes"].sum()),
                    "download_status_planned": "already_present" if raw["downloaded"] else "planned",
                    "download_reason": "full_ds007823_post_semantic_approval",
                }
            )
    subject_plan = pd.DataFrame(summary_rows).sort_values("subject_id", kind="stable")
    return file_plan, subject_plan


def execute_ds007823_full_download(file_plan: pd.DataFrame, *, execute: bool = False) -> pd.DataFrame:
    """Execute or dry-run exact-file downloads with pilot reuse."""

    updated = file_plan.copy()
    for index, row in updated.iterrows():
        target = Path(str(row["local_path"]))
        expected_size = int(row.get("size_bytes", 0))
        if not execute:
            updated.at[index, "downloaded"] = target.exists()
            updated.at[index, "notes"] = "dry_run_not_downloaded" if not target.exists() else "dry_run_already_present"
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists() and (expected_size <= 0 or target.stat().st_size == expected_size):
            updated.at[index, "downloaded"] = True
            updated.at[index, "notes"] = "already_present_expected_size"
            continue
        pilot_path = Path(str(row.get("pilot_reuse_path", ""))) if str(row.get("pilot_reuse_path", "")) else None
        if pilot_path is not None and pilot_path.exists() and (expected_size <= 0 or pilot_path.stat().st_size == expected_size):
            shutil.copy2(pilot_path, target)
            updated.at[index, "downloaded"] = True
            updated.at[index, "notes"] = "copied_from_raw_pilot"
            continue
        source_url = str(row.get("source_url", ""))
        if not source_url:
            raise RuntimeError(f"No source URL for file: {row['relative_path']}")
        urllib.request.urlretrieve(source_url, target)
        updated.at[index, "downloaded"] = target.exists()
        updated.at[index, "size_bytes"] = target.stat().st_size if target.exists() else 0
        updated.at[index, "notes"] = "downloaded"
    return updated


def audit_ds007823_raw_scope(plan: pd.DataFrame, *, max_total_raw_size_gb: float = 5.0) -> dict[str, Any]:
    """Audit that a raw plan is ds007823-only and within the configured size cap."""

    paths = plan.get("relative_path", pd.Series(dtype="string")).astype(str)
    ds007605_rows = int(paths.str.contains("ds007605", case=False, na=False).sum())
    other_dataset_rows = int(
        plan.get("dataset", pd.Series(dtype="string")).astype(str).ne(DATASET).sum()
    )
    sizes = pd.to_numeric(plan.get("size_bytes", pd.Series(dtype=float)), errors="coerce")
    total_size = int(sizes.fillna(0).sum())
    max_bytes = int(float(max_total_raw_size_gb) * 1024**3)
    raw_like_files = int(plan.get("raw_like", pd.Series(dtype=bool)).fillna(False).sum())
    primary_raw_files = int(plan.get("primary_raw_file", pd.Series(dtype=bool)).fillna(False).sum())
    safe = ds007605_rows == 0 and other_dataset_rows == 0 and total_size <= max_bytes
    return {
        "dataset": DATASET,
        "rows": int(len(plan)),
        "raw_like_files": raw_like_files,
        "primary_raw_files": primary_raw_files,
        "total_size_bytes": total_size,
        "total_size_gb": total_size / 1024**3,
        "max_total_raw_size_gb": float(max_total_raw_size_gb),
        "ds007605_rows": ds007605_rows,
        "other_dataset_rows": other_dataset_rows,
        "scope_safe": bool(safe),
    }


def write_table(frame: pd.DataFrame, output_path: str | Path) -> Path:
    """Write a CSV table."""

    output = resolve_project_path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)
    return output


def write_ds007823_raw_manifest(frame: pd.DataFrame, output_path: str | Path) -> Path:
    """Write a ds007823 Phase 3B raw manifest."""

    return write_table(frame, output_path)


def blocked_download_manifest(reason: str) -> pd.DataFrame:
    """Return a one-row manifest explaining why full download did not run."""

    return pd.DataFrame(
        [
            {
                "dataset": DATASET,
                "subject_id": "",
                "relative_path": "",
                "local_path": "",
                "source": "semantic_lock",
                "raw_like": False,
                "primary_raw_file": False,
                "size_bytes": 0,
                "planned_action": "blocked",
                "downloaded": False,
                "notes": reason,
            }
        ]
    )


def raw_gitignored_status() -> str:
    """Return git ignored status for full raw/interim/processed data."""

    try:
        result = subprocess.run(
            ["git", "status", "--ignored", "--short", "--", "data/raw", "data/interim", "data/processed"],
            cwd=resolve_project_path("."),
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError as exc:
        return f"git unavailable: {exc}"
    return result.stdout.strip() or "no ignored raw status output"


def require_download_allowed(lock: dict[str, Any]) -> None:
    """Small wrapper used by scripts to keep error wording consistent."""

    try:
        check_phase3b_permissions(lock, "raw_download")
    except SemanticLockError as exc:
        raise SemanticLockError(f"Full ds007823 raw download blocked: {exc}") from exc

