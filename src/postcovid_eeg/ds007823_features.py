"""ds007823 Phase 3A feature extraction readiness helpers."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from postcovid_eeg.channels import normalize_channel_name
from postcovid_eeg.pilot_features import (
    aperiodic_exponent_proxy,
    compute_bandpowers,
    derive_smoke_features,
    individual_alpha_frequency,
)


def _region_picks(channel_names: list[str], region_channels: list[str]) -> list[int]:
    wanted = {normalize_channel_name(channel) for channel in region_channels}
    return [
        index
        for index, channel in enumerate(channel_names)
        if normalize_channel_name(channel) in wanted
    ]


def compute_ds007823_psd_features(
    epochs: Any,
    *,
    config: dict[str, Any],
    subject_id: str,
    group_original: str,
    condition: str,
    threshold_uv: float,
) -> pd.DataFrame:
    """Compute non-inferential per-condition/per-region feature rows."""

    feature_config = config["features"]
    spectrum = epochs.compute_psd(
        method=str(feature_config["psd_method"]),
        fmin=float(feature_config["fmin"]),
        fmax=float(feature_config["fmax"]),
        verbose="ERROR",
    )
    psd = spectrum.get_data()
    freqs = spectrum.freqs
    rows = []
    regions = dict(config["candidate_regions"])
    regions["all_eeg"] = list(epochs.ch_names)
    for region, channels in regions.items():
        picks = _region_picks(list(epochs.ch_names), channels)
        if not picks:
            rows.append(
                _feature_row(
                    subject_id,
                    group_original,
                    condition,
                    region,
                    "",
                    "region_availability",
                    "region_channels_available",
                    np.nan,
                    epochs,
                    threshold_uv,
                    "failed",
                    "No configured channels available for this region.",
                )
            )
            continue
        region_psd = psd[:, picks, :]
        powers = compute_bandpowers(region_psd, freqs, config["frequency_bands"])
        ratios = derive_smoke_features(powers)
        total_power = float(np.nansum(list(powers.values())))
        for band, value in powers.items():
            rows.append(
                _feature_row(
                    subject_id,
                    group_original,
                    condition,
                    region,
                    ",".join(np.array(epochs.ch_names)[picks]),
                    "absolute_log_bandpower",
                    f"log_{band}_power",
                    float(np.log10(value)) if value > 0 else np.nan,
                    epochs,
                    threshold_uv,
                    "computed" if np.isfinite(value) and value > 0 else "failed",
                    "Technical feature readiness only.",
                )
            )
            relative = value / total_power if total_power and np.isfinite(value) else np.nan
            rows.append(
                _feature_row(
                    subject_id,
                    group_original,
                    condition,
                    region,
                    ",".join(np.array(epochs.ch_names)[picks]),
                    "relative_bandpower",
                    f"relative_{band}_power",
                    float(relative) if np.isfinite(relative) else np.nan,
                    epochs,
                    threshold_uv,
                    "computed" if np.isfinite(relative) else "failed",
                    "Technical feature readiness only.",
                )
            )
        for name, value in ratios.items():
            rows.append(
                _feature_row(
                    subject_id,
                    group_original,
                    condition,
                    region,
                    ",".join(np.array(epochs.ch_names)[picks]),
                    "spectral_ratio",
                    name,
                    value,
                    epochs,
                    threshold_uv,
                    "computed" if np.isfinite(value) else "failed",
                    "Technical feature readiness only.",
                )
            )
        if region in {"posterior", "occipital", "all_eeg"}:
            iaf = individual_alpha_frequency(region_psd, freqs)
            rows.append(
                _feature_row(
                    subject_id,
                    group_original,
                    condition,
                    region,
                    ",".join(np.array(epochs.ch_names)[picks]),
                    "individual_alpha_frequency",
                    "individual_alpha_frequency",
                    iaf,
                    epochs,
                    threshold_uv,
                    "computed" if np.isfinite(iaf) else "failed",
                    "Alpha peak readiness check only.",
                )
            )
        exponent = aperiodic_exponent_proxy(region_psd, freqs)
        rows.append(
            _feature_row(
                subject_id,
                group_original,
                condition,
                region,
                ",".join(np.array(epochs.ch_names)[picks]),
                "aperiodic_proxy",
                "aperiodic_exponent_proxy",
                exponent,
                epochs,
                threshold_uv,
                "computed" if np.isfinite(exponent) else "failed",
                "Log-log slope proxy; not a final specparam model.",
            )
        )
    return pd.DataFrame(rows)


def _feature_row(
    subject_id: str,
    group_original: str,
    condition: str,
    region: str,
    channel_or_region: str,
    family: str,
    name: str,
    value: float,
    epochs: Any,
    threshold_uv: float,
    status: str,
    notes: str,
) -> dict[str, Any]:
    epoch_length = float(epochs.tmax - epochs.tmin)
    return {
        "dataset": "ds007823",
        "subject_id": subject_id,
        "group_original": group_original,
        "condition": condition,
        "region": region,
        "channel_or_region": channel_or_region,
        "feature_family": family,
        "feature_name": name,
        "feature_value": value,
        "n_epochs_used": int(len(epochs)),
        "clean_data_seconds": float(len(epochs) * epoch_length),
        "sfreq_processed": float(epochs.info["sfreq"]),
        "amplitude_rejection_uv": float(threshold_uv),
        "psd_method": "welch",
        "feature_status": status,
        "notes": notes,
    }


def summarize_feature_missingness(feature_table: pd.DataFrame) -> pd.DataFrame:
    """Summarize feature computability by condition and feature name."""

    if feature_table.empty:
        return pd.DataFrame()
    return (
        feature_table.groupby(["condition", "region", "feature_name"], dropna=False)
        .agg(
            rows=("feature_status", "size"),
            computed_rows=("feature_status", lambda value: int((value == "computed").sum())),
            missing_rows=("feature_value", lambda value: int(value.isna().sum())),
        )
        .reset_index()
    )
