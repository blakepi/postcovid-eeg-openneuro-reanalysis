"""Phase 3B ds007823 preprocessing helpers with corrected clean-time accounting."""

# ruff: noqa: E501,I001,F401

from __future__ import annotations

from pathlib import Path
from typing import Any

import mne
import numpy as np
import pandas as pd

from postcovid_eeg.clean_time import compute_unique_interval_duration, validate_clean_seconds
from postcovid_eeg.config import resolve_project_path
from postcovid_eeg.ds007823_preprocessing import (
    detect_ds007823_bad_channels,
    load_ds007823_raw,
    prepare_ds007823_raw_for_preprocessing,
)
from postcovid_eeg.ds007823_semantics import check_phase3b_permissions, semantic_lock_hash


def compute_phase3b_clean_time_metrics(
    retained_epoch_onsets: list[float],
    *,
    epoch_length_sec: float,
    condition_start_sec: float,
    condition_duration_sec: float,
    raw_duration_sec: float,
    tolerance_sec: float = 1.0,
) -> dict[str, Any]:
    """Return naive and effective clean-time metrics for retained epochs."""

    retained_epoch_seconds_naive = float(len(retained_epoch_onsets) * float(epoch_length_sec))
    intervals = [
        (float(onset), float(onset) + float(epoch_length_sec))
        for onset in retained_epoch_onsets
    ]
    effective = compute_unique_interval_duration(intervals)
    validate_clean_seconds(
        effective_clean_data_seconds=effective,
        condition_duration_sec=condition_duration_sec,
        raw_duration_sec=raw_duration_sec,
        tolerance_sec=tolerance_sec,
    )
    return {
        "retained_epoch_seconds_naive": retained_epoch_seconds_naive,
        "effective_clean_data_seconds": effective,
        "clean_seconds_sanity_pass": True,
    }


def qc_status_from_metrics(
    *,
    effective_clean_data_seconds: float,
    bad_channel_fraction: float,
    rejected_epoch_fraction: float,
    condition_supported: bool,
    min_primary_sec: float = 60.0,
    max_bad_channel_fraction: float = 0.30,
    max_rejected_epoch_fraction: float = 0.50,
) -> str:
    """Classify a subject-condition row using technical QC thresholds only."""

    if not condition_supported:
        return "insufficient_condition_duration"
    if bad_channel_fraction > max_bad_channel_fraction:
        return "too_many_bad_channels"
    if rejected_epoch_fraction > max_rejected_epoch_fraction:
        return "too_many_rejected_epochs"
    if effective_clean_data_seconds >= min_primary_sec:
        return "pass"
    return "insufficient_clean_data"


def _events_with_computed_durations(events_path: str | Path, raw_duration_sec: float) -> pd.DataFrame:
    events = pd.read_csv(events_path, sep="\t")
    if not {"onset", "trial_type"} <= set(events.columns):
        raise ValueError(f"events.tsv lacks onset/trial_type columns: {events_path}")
    events = events.copy()
    events["onset"] = pd.to_numeric(events["onset"], errors="coerce")
    if "duration" in events:
        events["duration"] = pd.to_numeric(events["duration"], errors="coerce").fillna(0.0)
    else:
        events["duration"] = 0.0
    events = events.sort_values("onset", kind="stable").reset_index(drop=True)
    if (events["duration"] <= 0).all():
        next_onsets = events["onset"].shift(-1)
        events["duration"] = [
            max(0.0, float((next_onsets.iloc[i] if pd.notna(next_onsets.iloc[i]) else raw_duration_sec) - onset))
            for i, onset in enumerate(events["onset"])
        ]
    return events


def condition_segments_from_events(
    events_path: str | Path,
    *,
    label: str,
    raw_duration_sec: float,
) -> list[tuple[float, float]]:
    """Return exact-label condition segments from events.tsv."""

    events = _events_with_computed_durations(events_path, raw_duration_sec)
    selected = events[events["trial_type"].astype(str) == label]
    return [
        (float(row["onset"]), float(row["duration"]))
        for _, row in selected.iterrows()
        if float(row["duration"]) > 0
    ]


def event_label_audit_rows(
    *,
    subject_id: str,
    group_original: str,
    group_harmonized: str,
    sex: str,
    events_path: str | Path,
    raw_duration_sec: float,
    semantic_lock: dict[str, Any],
) -> list[dict[str, Any]]:
    """Build exact-label event support rows for eyes-closed/open and recovery deferral."""

    events = _events_with_computed_durations(events_path, raw_duration_sec)
    all_labels = ";".join(sorted(events["trial_type"].astype(str).unique()))
    rows = []
    conditions = semantic_lock.get("condition_semantics", {})
    for condition in ["eyes_closed", "eyes_open"]:
        condition_config = conditions.get(condition, {})
        labels = condition_config.get("approved_event_labels") or condition_config.get("approved_labels", [])
        label = str(labels[0]) if labels else condition
        segments = [
            (float(row["onset"]), float(row["duration"]))
            for _, row in events[events["trial_type"].astype(str) == label].iterrows()
            if float(row["duration"]) > 0
        ]
        duration = float(sum(duration for _, duration in segments))
        minimum = float(condition_config.get("minimum_condition_duration_sec", 0) or 0)
        if not segments:
            status = "missing_approved_label"
        elif duration < minimum:
            status = "insufficient_condition_duration"
        else:
            status = "supported"
        rows.append(
            {
                "dataset": "ds007823",
                "subject_id": subject_id,
                "group_original": group_original,
                "group_harmonized": group_harmonized,
                "sex": sex,
                "condition": condition,
                "approved_event_label": label,
                "label_present": bool(segments),
                "n_segments": int(len(segments)),
                "condition_duration_sec": duration,
                "minimum_condition_duration_sec": minimum,
                "condition_support_status": status,
                "human_review_required": False,
                "exclude_from_condition_specific_outputs": status != "supported",
                "all_observed_labels": all_labels,
                "notes": "Exact approved event label only; no inference.",
            }
        )
    rows.append(
        {
            "dataset": "ds007823",
            "subject_id": subject_id,
            "group_original": group_original,
            "group_harmonized": group_harmonized,
            "sex": sex,
            "condition": "recovery",
            "approved_event_label": "",
            "label_present": bool((events["trial_type"].astype(str) == "recovery").any()),
            "n_segments": int((events["trial_type"].astype(str) == "recovery").sum()),
            "condition_duration_sec": 0.0,
            "minimum_condition_duration_sec": 0.0,
            "condition_support_status": "unsupported",
            "human_review_required": False,
            "exclude_from_condition_specific_outputs": True,
            "all_observed_labels": all_labels,
            "notes": "Recovery deferred by human-approved Phase 3B policy.",
        }
    )
    return rows


def make_condition_epochs_from_segments(
    raw: mne.io.BaseRaw,
    segments: list[tuple[float, float]],
    *,
    epoch_length_sec: float,
    epoch_overlap: float,
    amplitude_rejection_uv: float,
) -> tuple[mne.Epochs | None, int, int, float, list[float]]:
    """Create fixed-length epochs and retain onset times for clean-time accounting."""

    total = 0
    retained = 0
    retained_onsets: list[float] = []
    retained_epochs: list[mne.Epochs] = []
    step = float(epoch_length_sec) * (1.0 - float(epoch_overlap))
    if step <= 0:
        raise ValueError("epoch_overlap must leave a positive epoch step.")
    for segment_start, segment_duration in segments:
        if segment_duration < epoch_length_sec:
            continue
        segment = raw.copy().crop(
            tmin=float(segment_start),
            tmax=float(segment_start) + float(segment_duration),
            include_tmax=False,
        )
        epochs = mne.make_fixed_length_epochs(
            segment,
            duration=float(epoch_length_sec),
            overlap=float(epoch_length_sec) * float(epoch_overlap),
            preload=True,
            reject_by_annotation=True,
            verbose="ERROR",
        )
        segment_total = len(epochs)
        total += segment_total
        if segment_total == 0:
            continue
        epochs.drop_bad(reject={"eeg": float(amplitude_rejection_uv) * 1e-6}, verbose="ERROR")
        if len(epochs) == 0:
            continue
        retained += len(epochs)
        retained_onsets.extend(float(segment_start) + int(selection) * step for selection in epochs.selection)
        retained_epochs.append(epochs)
    rejected_fraction = (total - retained) / total if total else 1.0
    if not retained_epochs:
        return None, total, retained, rejected_fraction, retained_onsets
    if len(retained_epochs) == 1:
        return retained_epochs[0], total, retained, rejected_fraction, retained_onsets
    return mne.concatenate_epochs(retained_epochs, add_offset=True, verbose="ERROR"), total, retained, rejected_fraction, retained_onsets


def process_subject_conditions(
    *,
    raw_file: str | Path,
    raw_root: str | Path,
    events_path: str | Path,
    subject_id: str,
    group_original: str,
    group_harmonized: str,
    sex: str,
    semantic_lock: dict[str, Any],
    config: dict[str, Any],
    return_epochs: bool = False,
) -> tuple[list[dict[str, Any]], dict[str, mne.Epochs]]:
    """Run full Phase 3B preprocessing for one subject and approved conditions."""

    raw = load_ds007823_raw(raw_file, raw_root)
    prepared = prepare_ds007823_raw_for_preprocessing(raw, config)
    settings = config["preprocessing"]
    threshold_uv = float(settings["amplitude_rejection_uv"]["eeg"])
    bad_channels = detect_ds007823_bad_channels(
        prepared,
        flat_channel_std_uv_threshold=float(settings.get("flat_channel_std_uv_threshold", 0.5)),
        high_amplitude_channel_uv_threshold=float(settings.get("high_amplitude_channel_uv_threshold", 500)),
    )
    bad_fraction = len(bad_channels) / max(1, len(prepared.ch_names))
    raw_duration = float(raw.n_times / raw.info["sfreq"])
    rows: list[dict[str, Any]] = []
    retained_epochs: dict[str, mne.Epochs] = {}
    clean_settings = config.get("clean_seconds", {})
    tolerance = float(clean_settings.get("tolerance_sec", 1.0))
    for condition in config["conditions"]["primary"]:
        condition_config = semantic_lock["condition_semantics"][condition]
        label = (condition_config.get("approved_event_labels") or condition_config.get("approved_labels"))[0]
        segments = condition_segments_from_events(events_path, label=label, raw_duration_sec=raw_duration)
        condition_duration = float(sum(duration for _, duration in segments))
        minimum_duration = float(condition_config.get("minimum_condition_duration_sec", 0) or 0)
        if not segments:
            status = "missing_approved_label"
            total = retained = 0
            rejected_fraction = 1.0
            naive = effective = 0.0
            epochs = None
        elif condition_duration < minimum_duration:
            status = "insufficient_condition_duration"
            total = retained = 0
            rejected_fraction = 1.0
            naive = effective = 0.0
            epochs = None
        else:
            epochs, total, retained, rejected_fraction, retained_onsets = make_condition_epochs_from_segments(
                prepared,
                segments,
                epoch_length_sec=float(settings["epoch_length_sec"]),
                epoch_overlap=float(settings["epoch_overlap"]),
                amplitude_rejection_uv=threshold_uv,
            )
            metrics = compute_phase3b_clean_time_metrics(
                retained_onsets,
                epoch_length_sec=float(settings["epoch_length_sec"]),
                condition_start_sec=0.0,
                condition_duration_sec=condition_duration,
                raw_duration_sec=raw_duration,
                tolerance_sec=tolerance,
            )
            naive = metrics["retained_epoch_seconds_naive"]
            effective = metrics["effective_clean_data_seconds"]
            status = qc_status_from_metrics(
                effective_clean_data_seconds=effective,
                bad_channel_fraction=bad_fraction,
                rejected_epoch_fraction=rejected_fraction,
                condition_supported=True,
                min_primary_sec=float(settings.get("min_effective_clean_data_sec_primary", 60)),
                max_bad_channel_fraction=float(settings.get("max_bad_channel_fraction", 0.30)),
                max_rejected_epoch_fraction=float(settings.get("max_rejected_epoch_fraction", 0.50)),
            )
            if epochs is not None and len(epochs) and status == "pass" and return_epochs:
                retained_epochs[condition] = epochs
        exclusion_reason = "" if status == "pass" else status
        rows.append(
            {
                "dataset": "ds007823",
                "subject_id": subject_id,
                "group_original": group_original,
                "group_harmonized": group_harmonized,
                "sex": sex,
                "condition": condition,
                "condition_support_status": "supported" if condition_duration >= minimum_duration and segments else status,
                "condition_duration_sec": condition_duration,
                "raw_duration_sec": raw_duration,
                "sfreq_original": float(raw.info["sfreq"]),
                "sfreq_processed": float(prepared.info["sfreq"]),
                "n_channels_raw": int(len(raw.ch_names)),
                "n_eeg_channels": int(len(prepared.ch_names)),
                "n_bad_channels_detected": int(len(bad_channels)),
                "bad_channel_fraction": float(bad_fraction),
                "n_epochs_total": int(total),
                "n_epochs_retained": int(retained),
                "rejected_epoch_fraction": float(rejected_fraction),
                "retained_epoch_seconds_naive": float(naive),
                "effective_clean_data_seconds": float(effective),
                "effective_clean_data_fraction_of_condition": float(effective / condition_duration) if condition_duration else 0.0,
                "filter_low_hz": float(settings["bandpass_hz"]["low"]),
                "filter_high_hz": float(settings["bandpass_hz"]["high"]),
                "amplitude_rejection_uv": threshold_uv,
                "reference": str(settings.get("reference")),
                "montage_status": "not_set_phase3b",
                "qc_status": status,
                "exclusion_reason": exclusion_reason,
                "notes": "Technical QC only; no group inference.",
                "semantic_lock_hash": semantic_lock_hash(semantic_lock),
            }
        )
    return rows, retained_epochs


def validate_clean_time_table(qc: pd.DataFrame, *, tolerance_sec: float = 1.0) -> pd.DataFrame:
    """Return row-level clean-time invariant audit."""

    rows = []
    for _, row in qc.iterrows():
        effective = float(row.get("effective_clean_data_seconds", 0) or 0)
        condition_duration = float(row.get("condition_duration_sec", 0) or 0)
        raw_duration = float(row.get("raw_duration_sec", 0) or 0)
        naive = float(row.get("retained_epoch_seconds_naive", 0) or 0)
        pass_flag = (
            effective <= condition_duration + tolerance_sec
            and effective <= raw_duration + tolerance_sec
            and effective <= naive + tolerance_sec
            and effective >= 0
        )
        rows.append(
            {
                "dataset": row.get("dataset", "ds007823"),
                "subject_id": row.get("subject_id", ""),
                "condition": row.get("condition", ""),
                "effective_clean_data_seconds": effective,
                "condition_duration_sec": condition_duration,
                "raw_duration_sec": raw_duration,
                "retained_epoch_seconds_naive": naive,
                "invariant_pass": bool(pass_flag),
                "notes": "effective <= condition/raw/naive and non-negative",
            }
        )
    return pd.DataFrame(rows)


def preprocess_ds007823_subject_condition(*_: Any, **__: Any) -> dict[str, Any]:
    """Compatibility placeholder; use process_subject_conditions for full Phase 3B."""

    raise RuntimeError("Use process_subject_conditions for approved full ds007823 Phase 3B.")


def run_ds007823_full_preprocessing(*, semantic_lock: dict[str, Any], config: dict[str, Any]) -> pd.DataFrame:
    """Permission check wrapper retained for tests."""

    check_phase3b_permissions(semantic_lock, "preprocessing")
    _ = config
    return pd.DataFrame()


def write_ds007823_preprocessing_qc(frame: pd.DataFrame, output_path: str | Path) -> Path:
    """Write the Phase 3B preprocessing QC table."""

    output = resolve_project_path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)
    return output


def provenance_hash_columns(frame: pd.DataFrame, semantic_lock: dict[str, Any]) -> pd.DataFrame:
    """Add minimal provenance hashes to a QC table."""

    output = frame.copy()
    output["semantic_lock_hash"] = semantic_lock_hash(semantic_lock)
    return output

