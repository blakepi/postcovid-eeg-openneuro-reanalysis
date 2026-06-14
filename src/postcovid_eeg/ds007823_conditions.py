"""ds007823 condition segmentation helpers for Phase 3A."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path
from typing import Any

import mne
import pandas as pd

PRIMARY_LABELS = {
    "eyes_closed": {"eyes_closed", "eyes closed"},
    "eyes_open": {"eyes_open", "eyes open"},
    "recovery": {"recovery"},
}


def _matches_condition(label: str, condition: str) -> bool:
    text = str(label).lower().strip()
    return any(token in text for token in PRIMARY_LABELS.get(condition, {condition}))


def ds007823_events_path(raw_file: str | Path) -> Path:
    """Return the adjacent BIDS events.tsv path for a ds007823 EDF file."""

    path = Path(raw_file)
    return path.with_name(path.name.replace("_eeg.edf", "_events.tsv"))


def apply_ds007823_event_annotations(raw: mne.io.BaseRaw, raw_file: str | Path) -> mne.io.BaseRaw:
    """Use BIDS events.tsv durations when EDF annotations are duration-less."""

    events_path = ds007823_events_path(raw_file)
    if not events_path.exists():
        return raw
    events = pd.read_csv(events_path, sep="\t")
    if not {"onset", "duration", "trial_type"} <= set(events.columns):
        return raw
    onsets = events["onset"].astype(float).tolist()
    durations = events["duration"].astype(float).tolist()
    if onsets and max(durations) == 0:
        raw_end = float(raw.n_times / raw.info["sfreq"])
        durations = [
            max(0.0, (onsets[index + 1] if index + 1 < len(onsets) else raw_end) - onset)
            for index, onset in enumerate(onsets)
        ]
    annotations = mne.Annotations(
        onset=onsets,
        duration=durations,
        description=events["trial_type"].astype(str).tolist(),
    )
    raw.set_annotations(annotations)
    return raw


def infer_eyes_closed_open_segments(
    raw: mne.io.BaseRaw,
    *,
    min_duration_sec: dict[str, float],
) -> pd.DataFrame:
    """Infer condition segments from raw annotations."""

    rows = []
    for condition in ["eyes_closed", "eyes_open", "recovery"]:
        segments = []
        labels = set()
        for onset, duration, description in zip(
            raw.annotations.onset,
            raw.annotations.duration,
            raw.annotations.description,
            strict=False,
        ):
            if _matches_condition(str(description), condition):
                segments.append((float(onset), float(duration)))
                labels.add(str(description))
        total_duration = sum(duration for _, duration in segments)
        minimum = float(min_duration_sec.get(condition, 0))
        if not segments:
            status = "unsupported"
        elif total_duration >= minimum:
            status = "supported"
        else:
            status = "partly_supported"
        if condition == "recovery" and status == "supported":
            status = "human_review_required"
        rows.append(
            {
                "condition": condition,
                "observed_labels": ";".join(sorted(labels)),
                "n_segments": len(segments),
                "condition_duration_sec": total_duration,
                "min_required_sec": minimum,
                "support_status": status,
                "human_review_required": condition == "recovery" or status != "supported",
                "segments": segments,
            }
        )
    return pd.DataFrame(rows)


def audit_ds007823_annotations(
    *,
    raw: mne.io.BaseRaw,
    subject_id: str,
    raw_file: str | Path,
    config: dict[str, Any],
) -> pd.DataFrame:
    """Build a condition segmentation audit for one ds007823 raw file."""

    durations = config["conditions"].get("min_condition_duration_sec", {})
    frame = infer_eyes_closed_open_segments(raw, min_duration_sec=durations)
    frame.insert(0, "dataset", "ds007823")
    frame.insert(1, "subject_id", subject_id)
    frame.insert(2, "raw_file", str(raw_file))
    frame["annotation_count"] = len(raw.annotations)
    frame["all_observed_labels"] = ";".join(sorted({str(x) for x in raw.annotations.description}))
    frame["notes"] = (
        "Condition labels inferred from raw annotations. Recovery is deferred unless reviewed."
    )
    return frame.drop(columns=["segments"])


def condition_segments(raw: mne.io.BaseRaw, condition: str) -> list[tuple[float, float]]:
    """Return raw annotation segments for one condition."""

    segments = []
    for onset, duration, description in zip(
        raw.annotations.onset,
        raw.annotations.duration,
        raw.annotations.description,
        strict=False,
    ):
        if _matches_condition(str(description), condition):
            segments.append((float(onset), float(duration)))
    return segments


def compute_condition_duration(segments: Iterable[tuple[float, float]]) -> float:
    """Return total condition duration from start-duration pairs."""

    return float(sum(float(duration) for _, duration in segments))


def extract_ds007823_condition_segments(
    raw: mne.io.BaseRaw,
    *,
    semantic_lock: dict[str, Any],
    condition: str,
) -> list[tuple[float, float]]:
    """Extract only human-approved ds007823 condition labels."""

    from postcovid_eeg.ds007823_semantics import get_approved_condition_labels

    approved_labels = get_approved_condition_labels(semantic_lock, condition)
    approved = {label.lower().strip() for label in approved_labels}
    segments = []
    for onset, duration, description in zip(
        raw.annotations.onset,
        raw.annotations.duration,
        raw.annotations.description,
        strict=False,
    ):
        if str(description).lower().strip() in approved:
            segments.append((float(onset), float(duration)))
    return segments


def audit_ds007823_condition_segments(
    *,
    raw: mne.io.BaseRaw,
    subject_id: str,
    raw_file: str | Path,
    semantic_lock: dict[str, Any],
    conditions: Iterable[str] = ("eyes_closed", "eyes_open", "recovery"),
) -> pd.DataFrame:
    """Audit approved Phase 3B condition segmentation for one ds007823 raw file."""

    from postcovid_eeg.ds007823_semantics import SemanticLockError, get_approved_condition_labels

    rows = []
    condition_semantics = semantic_lock.get("condition_semantics", {})
    for condition in conditions:
        condition_config = condition_semantics.get(condition, {})
        approved = bool(condition_config.get("approved"))
        labels: list[str] = []
        segments: list[tuple[float, float]] = []
        if approved:
            try:
                labels = get_approved_condition_labels(semantic_lock, condition)
                segments = extract_ds007823_condition_segments(
                    raw,
                    semantic_lock=semantic_lock,
                    condition=condition,
                )
            except SemanticLockError:
                approved = False
        duration = compute_condition_duration(segments)
        minimum = float(condition_config.get("minimum_condition_duration_sec", 0) or 0)
        if condition == "recovery" and not condition_config.get("use_in_phase3b", False):
            status = "human_review_required" if approved else "unsupported"
        elif not approved:
            status = "human_review_required"
        elif not segments:
            status = "unsupported"
        elif duration >= minimum:
            status = "supported"
        elif condition_config.get("include_partly_supported", False):
            status = "partly_supported_included_by_policy"
        else:
            status = "partly_supported_excluded_by_policy"
        rows.append(
            {
                "dataset": "ds007823",
                "subject_id": subject_id,
                "raw_file": str(raw_file),
                "condition": condition,
                "condition_status": status,
                "condition_duration_sec": duration,
                "event_labels_used": ";".join(labels),
                "n_segments": len(segments),
                "segmentation_notes": "Uses only labels approved in semantic lock.",
            }
        )
    return pd.DataFrame(rows)


def make_condition_epochs(
    raw: mne.io.BaseRaw,
    condition: str,
    *,
    epoch_length_sec: float,
    epoch_overlap: float,
) -> mne.Epochs | None:
    """Create fixed-length epochs within condition segments."""

    epochs = []
    for onset, duration in condition_segments(raw, condition):
        if duration < epoch_length_sec:
            continue
        segment = raw.copy().crop(tmin=onset, tmax=onset + duration, include_tmax=False)
        epochs.append(
            mne.make_fixed_length_epochs(
                segment,
                duration=epoch_length_sec,
                overlap=epoch_length_sec * epoch_overlap,
                preload=True,
                reject_by_annotation=True,
                verbose="ERROR",
            )
        )
    if not epochs:
        return None
    return mne.concatenate_epochs(epochs, add_offset=True, verbose="ERROR")


def validate_condition_durations(condition_audit: pd.DataFrame) -> pd.DataFrame:
    """Summarize expanded-pilot condition support."""

    if condition_audit.empty:
        return pd.DataFrame()
    return (
        condition_audit.groupby(["condition", "support_status"], dropna=False)
        .agg(
            n_subject_files=("subject_id", "nunique"),
            median_duration_sec=("condition_duration_sec", "median"),
            min_duration_sec=("condition_duration_sec", "min"),
            max_duration_sec=("condition_duration_sec", "max"),
        )
        .reset_index()
    )


def write_condition_segmentation_report(condition_audit: pd.DataFrame, output: str | Path) -> None:
    """Write the Phase 3A condition segmentation report."""

    summary = validate_condition_durations(condition_audit)
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Phase 3A ds007823 Condition Segmentation Report",
        "",
        "This report validates technical condition segmentation only. It makes no EEG claims.",
        "",
        "## Condition Support Summary",
        "",
        _markdown_table(summary) if not summary.empty else "_No condition rows._",
        "",
        "Recommendation: use eyes_closed and eyes_open as primary supported conditions if "
        "all selected files meet duration thresholds. Keep recovery deferred until human review.",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def observed_labels(labels: Iterable[str]) -> str:
    """Return stable label text for reports."""

    return ";".join(sorted({str(label) for label in labels}))


def _markdown_table(frame: pd.DataFrame) -> str:
    headers = [str(column) for column in frame.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in frame.fillna("").iterrows():
        lines.append("| " + " | ".join(str(row[column]) for column in frame.columns) + " |")
    return "\n".join(lines)
