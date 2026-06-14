"""Raw EEG reading and summary helpers for the Phase 2 pilot."""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Any

import mne
import pandas as pd

from postcovid_eeg.raw_download import is_primary_raw_file


def _entity(filename: str, entity: str) -> str | None:
    match = re.search(rf"(?:^|_){entity}-([^_]+)", filename)
    return match.group(1) if match else None


def read_raw_pilot_file(
    path: str | Path,
    bids_root: str | Path | None = None,
    preload: bool = False,
) -> tuple[mne.io.BaseRaw, str]:
    """Read one pilot raw file with MNE-BIDS first, then extension fallbacks."""

    raw_path = Path(path)
    errors: list[str] = []
    if bids_root is not None:
        try:
            from mne_bids import BIDSPath, read_raw_bids

            bids_path = BIDSPath(
                root=Path(bids_root),
                subject=_entity(raw_path.name, "sub"),
                task=_entity(raw_path.name, "task"),
                run=_entity(raw_path.name, "run"),
                suffix="eeg",
                extension=raw_path.suffix,
                datatype="eeg",
                check=False,
            )
            raw = read_raw_bids(bids_path, verbose="ERROR")
            if preload:
                raw.load_data()
            return raw, "mne_bids.read_raw_bids"
        except Exception as exc:
            errors.append(f"mne_bids:{exc}")

    extension = raw_path.suffix.lower()
    try:
        if extension == ".vhdr":
            return (
                mne.io.read_raw_brainvision(raw_path, preload=preload, verbose="ERROR"),
                "mne.io.read_raw_brainvision",
            )
        if extension == ".set":
            return (
                mne.io.read_raw_eeglab(raw_path, preload=preload, verbose="ERROR"),
                "mne.io.read_raw_eeglab",
            )
        if extension == ".edf":
            return (
                mne.io.read_raw_edf(raw_path, preload=preload, verbose="ERROR"),
                "mne.io.read_raw_edf",
            )
        if extension == ".bdf":
            return (
                mne.io.read_raw_bdf(raw_path, preload=preload, verbose="ERROR"),
                "mne.io.read_raw_bdf",
            )
        if extension == ".fif":
            return (
                mne.io.read_raw_fif(raw_path, preload=preload, verbose="ERROR"),
                "mne.io.read_raw_fif",
            )
        if extension == ".cdt":
            return (
                mne.io.read_raw_curry(raw_path, preload=preload, verbose="ERROR"),
                "mne.io.read_raw_curry",
            )
    except Exception as exc:
        errors.append(f"fallback:{exc}")
    raise RuntimeError(f"Could not read {raw_path}: {' | '.join(errors)}")


def annotation_counts(raw: mne.io.BaseRaw) -> dict[str, int]:
    """Return annotation-description counts for a raw object."""

    if raw.annotations is None or len(raw.annotations) == 0:
        return {}
    return dict(Counter(str(item) for item in raw.annotations.description))


def summarize_raw_object(
    raw: mne.io.BaseRaw,
    *,
    dataset: str,
    subject_id: str,
    raw_path: str | Path,
    reader_used: str,
) -> dict[str, Any]:
    """Summarize a loaded raw object without interpreting scientific effects."""

    channel_types = raw.get_channel_types()
    counts = Counter(channel_types)
    annotations = annotation_counts(raw)
    try:
        events, _ = mne.events_from_annotations(raw, verbose="ERROR")
        event_count = int(len(events))
    except Exception:
        event_count = 0
    sfreq = float(raw.info["sfreq"])
    duration = float(raw.n_times / sfreq) if sfreq else 0.0
    return {
        "dataset": dataset,
        "subject_id": subject_id,
        "raw_path": str(raw_path),
        "task": _entity(Path(raw_path).name, "task") or "",
        "run": _entity(Path(raw_path).name, "run") or "",
        "reader_used": reader_used,
        "load_status": "loaded",
        "error": "",
        "sampling_frequency": sfreq,
        "n_channels": int(len(raw.ch_names)),
        "n_eeg_channels": int(counts.get("eeg", 0)),
        "channel_types": ";".join(f"{key}:{value}" for key, value in sorted(counts.items())),
        "duration_sec": duration,
        "reference": str(raw.info.get("custom_ref_applied", "")),
        "line_frequency": raw.info.get("line_freq"),
        "annotations_present": bool(annotations),
        "annotation_count": int(sum(annotations.values())),
        "annotation_descriptions": ";".join(sorted(annotations)),
        "event_count_from_annotations": event_count,
    }


def failed_raw_summary(
    *,
    dataset: str,
    subject_id: str,
    raw_path: str | Path,
    error: str,
) -> dict[str, Any]:
    """Return a schema-compatible failed-load row."""

    return {
        "dataset": dataset,
        "subject_id": subject_id,
        "raw_path": str(raw_path),
        "task": _entity(Path(raw_path).name, "task") or "",
        "run": _entity(Path(raw_path).name, "run") or "",
        "reader_used": "",
        "load_status": "failed",
        "error": error,
        "sampling_frequency": pd.NA,
        "n_channels": pd.NA,
        "n_eeg_channels": pd.NA,
        "channel_types": "",
        "duration_sec": pd.NA,
        "reference": "",
        "line_frequency": pd.NA,
        "annotations_present": False,
        "annotation_count": 0,
        "annotation_descriptions": "",
        "event_count_from_annotations": 0,
    }


def primary_raw_files_from_manifest(manifest: pd.DataFrame) -> pd.DataFrame:
    """Return manifest rows that should be opened directly."""

    if manifest.empty or "local_path" not in manifest:
        return pd.DataFrame()
    mask = manifest["local_path"].astype(str).map(is_primary_raw_file)
    if "downloaded" in manifest:
        mask &= manifest["downloaded"].astype(bool)
    return manifest.loc[mask].copy()
