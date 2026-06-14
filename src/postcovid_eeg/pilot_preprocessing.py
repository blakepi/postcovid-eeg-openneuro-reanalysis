"""Conservative raw-pilot preprocessing helpers."""

from __future__ import annotations

from typing import Any

import mne


def make_pilot_preprocessed_epochs(
    raw: mne.io.BaseRaw,
    config: dict[str, Any],
) -> tuple[mne.Epochs, dict[str, Any]]:
    """Create conservative fixed-length pilot epochs for QC smoke testing."""

    settings = config.get("pilot_preprocessing", {})
    duration = float(settings.get("epoch_length_sec", 4.0))
    overlap_fraction = float(settings.get("epoch_overlap", 0.5))
    overlap = duration * overlap_fraction
    low = float(settings.get("bandpass_hz", {}).get("low", 0.5))
    high = float(settings.get("bandpass_hz", {}).get("high", 45.0))
    target_sfreq = float(settings.get("resample_hz", 200))
    reject_uv = float(settings.get("amplitude_rejection_uv", {}).get("eeg", 150))

    working = raw.copy().pick("eeg")
    if len(working.ch_names) == 0:
        raise RuntimeError("No EEG channels available for pilot preprocessing.")

    original_sfreq = float(working.info["sfreq"])
    original_channels = len(working.ch_names)
    working.load_data()
    try:
        working.filter(low, high, verbose="ERROR")
    except Exception as exc:
        raise RuntimeError(f"Bandpass filter failed: {exc}") from exc
    if original_sfreq != target_sfreq:
        working.resample(target_sfreq, verbose="ERROR")
    if settings.get("reference", "common_average") == "common_average":
        try:
            working.set_eeg_reference("average", projection=False, verbose="ERROR")
        except Exception:
            pass

    epochs = mne.make_fixed_length_epochs(
        working,
        duration=duration,
        overlap=overlap,
        preload=True,
        reject_by_annotation=True,
        verbose="ERROR",
    )
    initial_epochs = len(epochs)
    epochs.drop_bad(reject={"eeg": reject_uv * 1e-6}, verbose="ERROR")
    retained_epochs = len(epochs)
    rejected_fraction = (
        (initial_epochs - retained_epochs) / initial_epochs if initial_epochs else 1.0
    )
    metrics = {
        "original_sampling_frequency": original_sfreq,
        "final_sampling_frequency": float(epochs.info["sfreq"]),
        "n_eeg_channels": original_channels,
        "initial_epochs": int(initial_epochs),
        "retained_epochs": int(retained_epochs),
        "rejected_fraction": float(rejected_fraction),
        "clean_seconds": float(retained_epochs * duration),
        "epoch_length_sec": duration,
    }
    return epochs, metrics


def qc_status(metrics: dict[str, Any], config: dict[str, Any]) -> str:
    """Classify non-inferential pilot QC status."""

    settings = config.get("pilot_preprocessing", {})
    minimum = float(settings.get("min_clean_data_sec_smoke_test", 30))
    if float(metrics.get("clean_seconds", 0)) >= minimum:
        return "smoke_test_pass"
    return "low_clean_data"
