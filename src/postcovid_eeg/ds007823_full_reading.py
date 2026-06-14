"""Full-cohort ds007823 raw-reading helpers for Phase 3B."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from postcovid_eeg.config import resolve_project_path
from postcovid_eeg.raw_download import is_primary_raw_file
from postcovid_eeg.raw_reading import failed_raw_summary, read_raw_pilot_file, summarize_raw_object


def read_ds007823_raw_file(
    raw_file: str | Path,
    *,
    raw_root: str | Path = "data/raw/ds007823",
    preload: bool = False,
):
    """Read one ds007823 raw file with existing MNE-BIDS/fallback logic."""

    return read_raw_pilot_file(raw_file, bids_root=resolve_project_path(raw_root), preload=preload)


def summarize_ds007823_raw(raw, *, subject_id: str, raw_file: str | Path, reader_used: str) -> dict:
    """Return the Phase 3B raw-reading schema for one loaded raw file."""

    row = summarize_raw_object(
        raw,
        dataset="ds007823",
        subject_id=subject_id,
        raw_path=raw_file,
        reader_used=reader_used,
    )
    return {
        "dataset": row["dataset"],
        "subject_id": row["subject_id"],
        "raw_file": row["raw_path"],
        "reader_used": row["reader_used"],
        "load_success": row["load_status"] == "loaded",
        "load_error_if_any": row["error"],
        "sfreq": row["sampling_frequency"],
        "duration_sec": row["duration_sec"],
        "n_channels": row["n_channels"],
        "n_eeg_channels": row["n_eeg_channels"],
        "reference": row["reference"],
        "line_frequency": row["line_frequency"],
        "annotations_count": row["annotation_count"],
        "events_count": row["event_count_from_annotations"],
    }


def validate_ds007823_full_raw_reading(
    manifest: pd.DataFrame,
    *,
    raw_root: str | Path = "data/raw/ds007823",
) -> pd.DataFrame:
    """Load all primary ds007823 raw files listed in a manifest."""

    rows = []
    if manifest.empty:
        return pd.DataFrame()
    mask = manifest["local_path"].astype(str).map(is_primary_raw_file)
    if "downloaded" in manifest:
        mask &= manifest["downloaded"].astype(bool)
    for _, item in manifest.loc[mask].iterrows():
        raw_file = Path(str(item["local_path"]))
        subject_id = str(item.get("subject_id", ""))
        try:
            raw, reader = read_ds007823_raw_file(raw_file, raw_root=raw_root, preload=False)
            rows.append(
                summarize_ds007823_raw(
                    raw,
                    subject_id=subject_id,
                    raw_file=raw_file,
                    reader_used=reader,
                )
            )
        except Exception as exc:  # pragma: no cover - exercised against real raw files
            failed = failed_raw_summary(
                dataset="ds007823",
                subject_id=subject_id,
                raw_path=raw_file,
                error=str(exc),
            )
            rows.append(
                {
                    "dataset": "ds007823",
                    "subject_id": subject_id,
                    "raw_file": failed["raw_path"],
                    "reader_used": "",
                    "load_success": False,
                    "load_error_if_any": failed["error"],
                    "sfreq": pd.NA,
                    "duration_sec": pd.NA,
                    "n_channels": pd.NA,
                    "n_eeg_channels": pd.NA,
                    "reference": "",
                    "line_frequency": pd.NA,
                    "annotations_count": 0,
                    "events_count": 0,
                }
            )
    return pd.DataFrame(rows)
