"""ds007823 Phase 3A preprocessing and QC helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import mne
import numpy as np
import pandas as pd

from postcovid_eeg.ds007823_conditions import (
    apply_ds007823_event_annotations,
    make_condition_epochs,
)
from postcovid_eeg.raw_reading import read_raw_pilot_file


def load_ds007823_raw(raw_file: str | Path, raw_root: str | Path) -> mne.io.BaseRaw:
    """Load a ds007823 EDF pilot file."""

    raw, _ = read_raw_pilot_file(raw_file, bids_root=raw_root, preload=False)
    return apply_ds007823_event_annotations(raw, raw_file)


def prepare_ds007823_raw_for_preprocessing(
    raw: mne.io.BaseRaw,
    config: dict[str, Any],
) -> mne.io.BaseRaw:
    """Apply conservative ds007823 preparation before epoching."""

    settings = config["preprocessing"]
    working = raw.copy().pick("eeg")
    working.load_data()
    low = float(settings["bandpass_hz"]["low"])
    high = float(settings["bandpass_hz"]["high"])
    working.filter(low, high, verbose="ERROR")
    target = float(settings["resample_hz"])
    if abs(float(working.info["sfreq"]) - target) > 1e-6:
        working.resample(target, verbose="ERROR")
    if settings.get("reference") == "common_average":
        working.set_eeg_reference("average", projection=False, verbose="ERROR")
    return working


def detect_ds007823_bad_channels(
    raw: mne.io.BaseRaw,
    *,
    flat_channel_std_uv_threshold: float,
    high_amplitude_channel_uv_threshold: float,
) -> list[str]:
    """Detect simple flat or extreme-amplitude channels in microvolt units."""

    data = raw.get_data(picks="eeg") * 1e6
    channel_names = [raw.ch_names[index] for index in mne.pick_types(raw.info, eeg=True)]
    std_uv = np.nanstd(data, axis=1)
    max_abs_uv = np.nanmax(np.abs(data), axis=1)
    bad = []
    for name, std, max_abs in zip(channel_names, std_uv, max_abs_uv, strict=False):
        if std < flat_channel_std_uv_threshold or max_abs > high_amplitude_channel_uv_threshold:
            bad.append(name)
    return bad


def apply_ds007823_epoch_rejection(
    epochs: mne.Epochs | None,
    *,
    amplitude_rejection_uv: float,
) -> tuple[mne.Epochs | None, int, int, float, float]:
    """Drop high-amplitude epochs and return counts plus clean seconds."""

    if epochs is None:
        return None, 0, 0, 1.0, 0.0
    total = len(epochs)
    epochs.drop_bad(reject={"eeg": amplitude_rejection_uv * 1e-6}, verbose="ERROR")
    retained = len(epochs)
    rejected_fraction = (total - retained) / total if total else 1.0
    duration = float(epochs.tmax - epochs.tmin) if retained else 0.0
    return epochs, total, retained, rejected_fraction, retained * duration


def compute_ds007823_qc_metrics(
    *,
    subject_id: str,
    group_original: str,
    sex: str,
    condition: str,
    raw_file: str | Path,
    raw: mne.io.BaseRaw,
    prepared: mne.io.BaseRaw,
    condition_duration_sec: float,
    bad_channels: list[str],
    epoch_counts: tuple[mne.Epochs | None, int, int, float, float],
    threshold_uv: float,
    config: dict[str, Any],
    condition_support_status: str,
) -> dict[str, Any]:
    """Create one QC row."""

    _, total, retained, rejected_fraction, clean_seconds = epoch_counts
    settings = config["preprocessing"]
    minimums = settings["min_clean_data_sec_primary"]
    min_clean = float(minimums.get(condition, settings.get("min_clean_data_sec_secondary", 60)))
    bad_fraction = len(bad_channels) / max(1, len(prepared.ch_names))
    if clean_seconds >= min_clean and rejected_fraction <= float(
        settings["max_rejected_epoch_fraction_primary"]
    ):
        qc_status = "pass"
    elif clean_seconds > 0:
        qc_status = "warn_low_retention"
    else:
        qc_status = "fail_no_clean_epochs"
    return {
        "dataset": "ds007823",
        "subject_id": subject_id,
        "group_original": group_original,
        "sex": sex,
        "condition": condition,
        "raw_file": str(raw_file),
        "raw_duration_sec": float(raw.n_times / raw.info["sfreq"]),
        "condition_duration_sec": float(condition_duration_sec),
        "sfreq_original": float(raw.info["sfreq"]),
        "sfreq_processed": float(prepared.info["sfreq"]),
        "n_channels_raw": int(len(raw.ch_names)),
        "n_eeg_channels": int(len(prepared.ch_names)),
        "n_bad_channels_detected": int(len(bad_channels)),
        "bad_channel_fraction": float(bad_fraction),
        "n_epochs_total": int(total),
        "n_epochs_retained": int(retained),
        "rejected_epoch_fraction": float(rejected_fraction),
        "clean_data_seconds": float(clean_seconds),
        "amplitude_rejection_uv": float(threshold_uv),
        "filter_low_hz": float(settings["bandpass_hz"]["low"]),
        "filter_high_hz": float(settings["bandpass_hz"]["high"]),
        "reference": str(settings.get("reference")),
        "montage_status": "not_set_phase3a",
        "condition_support_status": condition_support_status,
        "qc_status": qc_status,
        "notes": "Technical QC only; group labels are not interpreted clinically.",
    }


def run_ds007823_preprocessing_for_subject(
    *,
    raw_file: str | Path,
    raw_root: str | Path,
    subject_id: str,
    group_original: str,
    sex: str,
    condition_audit: pd.DataFrame,
    config: dict[str, Any],
    threshold_uv: float,
) -> tuple[list[dict[str, Any]], dict[str, mne.Epochs]]:
    """Run condition-specific preprocessing for one subject/file."""

    raw = load_ds007823_raw(raw_file, raw_root)
    prepared = prepare_ds007823_raw_for_preprocessing(raw, config)
    settings = config["preprocessing"]
    bad_channels = detect_ds007823_bad_channels(
        prepared,
        flat_channel_std_uv_threshold=float(settings["flat_channel_std_uv_threshold"]),
        high_amplitude_channel_uv_threshold=float(settings["high_amplitude_channel_uv_threshold"]),
    )
    rows = []
    retained_epochs: dict[str, mne.Epochs] = {}
    for condition in config["conditions"]["primary_conditions"]:
        audit_row = condition_audit[
            (condition_audit["subject_id"] == subject_id)
            & (condition_audit["condition"] == condition)
        ]
        condition_duration = (
            float(audit_row["condition_duration_sec"].iloc[0]) if not audit_row.empty else 0.0
        )
        support = (
            str(audit_row["support_status"].iloc[0]) if not audit_row.empty else "unsupported"
        )
        epochs = make_condition_epochs(
            prepared,
            condition,
            epoch_length_sec=float(settings["epoch_length_sec"]),
            epoch_overlap=float(settings["epoch_overlap"]),
        )
        epochs, total, retained, rejected_fraction, clean_seconds = apply_ds007823_epoch_rejection(
            epochs,
            amplitude_rejection_uv=threshold_uv,
        )
        if epochs is not None and len(epochs):
            retained_epochs[condition] = epochs
        rows.append(
            compute_ds007823_qc_metrics(
                subject_id=subject_id,
                group_original=group_original,
                sex=sex,
                condition=condition,
                raw_file=raw_file,
                raw=raw,
                prepared=prepared,
                condition_duration_sec=condition_duration,
                bad_channels=bad_channels,
                epoch_counts=(epochs, total, retained, rejected_fraction, clean_seconds),
                threshold_uv=threshold_uv,
                config=config,
                condition_support_status=support,
            )
        )
    return rows, retained_epochs
