"""Feature-definition utilities using synthetic PSDs for Phase 0 tests only."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np


@dataclass(frozen=True)
class FeatureFamily:
    """One planned feature family from config/features.yaml."""

    name: str
    tier: str
    description: str
    config: dict[str, Any]


def validate_frequency_bands(bands: dict[str, list[float]]) -> None:
    """Validate frequency band definitions."""

    for name, values in bands.items():
        if len(values) != 2:
            raise ValueError(f"Band {name} must have exactly two bounds.")
        low, high = float(values[0]), float(values[1])
        if low < 0 or high <= low:
            raise ValueError(f"Band {name} has invalid bounds: {values}")


def bandpower_from_psd(freqs: np.ndarray, psd: np.ndarray, fmin: float, fmax: float) -> float:
    """Integrate PSD values in a frequency band."""

    freqs = np.asarray(freqs, dtype=float)
    psd = np.asarray(psd, dtype=float)
    mask = (freqs >= fmin) & (freqs <= fmax)
    if mask.sum() < 2:
        raise ValueError(f"Frequency band has fewer than two bins: {fmin}-{fmax} Hz")
    values = psd[..., mask]
    power = np.trapezoid(values, freqs[mask], axis=-1)
    return float(np.mean(power))


def relative_bandpower_from_psd(
    freqs: np.ndarray,
    psd: np.ndarray,
    band: tuple[float, float],
    total_band: tuple[float, float],
) -> float:
    """Return band power divided by total-band power."""

    numerator = bandpower_from_psd(freqs, psd, band[0], band[1])
    denominator = bandpower_from_psd(freqs, psd, total_band[0], total_band[1])
    if denominator <= 0:
        raise ValueError("Total bandpower must be positive for relative bandpower.")
    return numerator / denominator


def compute_slowness_index_from_bandpowers(bandpowers: dict[str, float]) -> float:
    """Compute planned slowing index: (delta + theta) / (alpha + beta)."""

    denominator = bandpowers.get("alpha", 0.0) + bandpowers.get("beta", 0.0)
    if denominator <= 0:
        raise ValueError("alpha + beta bandpower must be positive.")
    return (bandpowers.get("delta", 0.0) + bandpowers.get("theta", 0.0)) / denominator


def compute_theta_alpha_ratio_from_bandpowers(bandpowers: dict[str, float]) -> float:
    """Compute theta/alpha ratio."""

    alpha = bandpowers.get("alpha", 0.0)
    if alpha <= 0:
        raise ValueError("alpha bandpower must be positive.")
    return bandpowers.get("theta", 0.0) / alpha


def compute_theta_beta_ratio_from_bandpowers(bandpowers: dict[str, float]) -> float:
    """Compute theta/beta ratio."""

    beta = bandpowers.get("beta", 0.0)
    if beta <= 0:
        raise ValueError("beta bandpower must be positive.")
    return bandpowers.get("theta", 0.0) / beta


def feature_families_from_config(config: dict[str, Any]) -> list[FeatureFamily]:
    """Return primary and secondary feature families from config."""

    families: list[FeatureFamily] = []
    for tier_key, tier in (
        ("primary_feature_families", "primary"),
        ("secondary_feature_families", "secondary"),
    ):
        values = config.get(tier_key, [])
        names = values if isinstance(values, list) else list(values)
        for name in names:
            detail = values.get(name, {}) if isinstance(values, dict) else {}
            families.append(FeatureFamily(str(name), tier, detail.get("description", ""), detail))
    return families


def validate_feature_plan(config: dict[str, Any]) -> None:
    """Raise when the planned feature config is too incomplete to audit."""

    validate_frequency_bands(config.get("frequency_bands", {}))
    primary = set(config.get("primary_feature_families", []))
    required = {
        "frontal_central_theta",
        "slowing_index",
        "posterior_alpha_power",
        "individual_alpha_frequency",
        "aperiodic_exponent",
    }
    missing = sorted(required - primary)
    if missing:
        raise ValueError(f"Missing required primary feature families: {', '.join(missing)}")
