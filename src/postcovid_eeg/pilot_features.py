"""Non-inferential pilot feature smoke-test helpers."""

from __future__ import annotations

from typing import Any

import numpy as np


def compute_bandpowers(
    psd: np.ndarray,
    freqs: np.ndarray,
    bands: dict[str, list[float]],
) -> dict[str, float]:
    """Compute mean/integrated bandpower values from a PSD array."""

    spectrum = np.asarray(psd, dtype=float)
    frequency = np.asarray(freqs, dtype=float)
    if spectrum.ndim > 1:
        axes = tuple(range(spectrum.ndim - 1))
        spectrum = np.nanmean(spectrum, axis=axes)
    powers: dict[str, float] = {}
    for band, limits in bands.items():
        low, high = float(limits[0]), float(limits[1])
        mask = (frequency >= low) & (frequency < high)
        powers[band] = (
            float(np.trapezoid(spectrum[mask], frequency[mask]))
            if mask.any()
            else np.nan
        )
    return powers


def derive_smoke_features(bandpowers: dict[str, float]) -> dict[str, float]:
    """Derive simple ratios for technical feasibility only."""

    delta = bandpowers.get("delta", np.nan)
    theta = bandpowers.get("theta", np.nan)
    alpha = bandpowers.get("alpha", np.nan)
    beta = bandpowers.get("beta", np.nan)
    return {
        "slowing_index": float((delta + theta) / (alpha + beta))
        if np.isfinite(alpha + beta) and (alpha + beta) != 0
        else np.nan,
        "theta_alpha_ratio": float(theta / alpha) if np.isfinite(alpha) and alpha != 0 else np.nan,
        "theta_beta_ratio": float(theta / beta) if np.isfinite(beta) and beta != 0 else np.nan,
    }


def individual_alpha_frequency(psd: np.ndarray, freqs: np.ndarray) -> float:
    """Return the alpha-bin frequency with maximum power, when available."""

    spectrum = np.asarray(psd, dtype=float)
    frequency = np.asarray(freqs, dtype=float)
    if spectrum.ndim > 1:
        spectrum = np.nanmean(spectrum, axis=tuple(range(spectrum.ndim - 1)))
    mask = (frequency >= 8.0) & (frequency <= 13.0)
    if not mask.any():
        return np.nan
    alpha_freqs = frequency[mask]
    alpha_power = spectrum[mask]
    if not np.isfinite(alpha_power).any():
        return np.nan
    return float(alpha_freqs[int(np.nanargmax(alpha_power))])


def aperiodic_exponent_proxy(psd: np.ndarray, freqs: np.ndarray) -> float:
    """Compute a smoke-test log-log slope proxy, not a final specparam model."""

    spectrum = np.asarray(psd, dtype=float)
    frequency = np.asarray(freqs, dtype=float)
    if spectrum.ndim > 1:
        spectrum = np.nanmean(spectrum, axis=tuple(range(spectrum.ndim - 1)))
    mask = (frequency >= 2.0) & (frequency <= 40.0) & (spectrum > 0)
    if int(mask.sum()) < 3:
        return np.nan
    slope, _ = np.polyfit(np.log10(frequency[mask]), np.log10(spectrum[mask]), 1)
    return float(-slope)


def smoke_test_features_from_epochs(epochs: Any, bands: dict[str, list[float]]) -> dict[str, Any]:
    """Compute non-inferential PSD and bandpower smoke-test features."""

    spectrum = epochs.compute_psd(method="welch", fmin=1.0, fmax=45.0, verbose="ERROR")
    psd = spectrum.get_data()
    freqs = spectrum.freqs
    bandpowers = compute_bandpowers(psd, freqs, bands)
    features: dict[str, Any] = {f"bandpower_{key}": value for key, value in bandpowers.items()}
    total = float(np.nansum(list(bandpowers.values())))
    for key, value in bandpowers.items():
        features[f"relative_{key}"] = (
            float(value / total)
            if total and np.isfinite(value)
            else np.nan
        )
    features.update(derive_smoke_features(bandpowers))
    features["individual_alpha_frequency"] = individual_alpha_frequency(psd, freqs)
    features["aperiodic_exponent_proxy"] = aperiodic_exponent_proxy(psd, freqs)
    features["feature_status"] = "computed"
    features["notes"] = "Pilot smoke-test only; no group statistics or scientific claims."
    return features
