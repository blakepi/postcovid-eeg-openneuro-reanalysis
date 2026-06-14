import numpy as np

from postcovid_eeg.pilot_features import (
    compute_bandpowers,
    derive_smoke_features,
    individual_alpha_frequency,
)


def test_compute_bandpowers_and_ratios() -> None:
    freqs = np.arange(1, 31, dtype=float)
    psd = np.ones_like(freqs)
    bands = {"delta": [1, 4], "theta": [4, 8], "alpha": [8, 13], "beta": [13, 30]}

    powers = compute_bandpowers(psd, freqs, bands)
    features = derive_smoke_features(powers)

    assert powers["alpha"] > 0
    assert "theta_alpha_ratio" in features


def test_individual_alpha_frequency_returns_peak() -> None:
    freqs = np.arange(1, 31, dtype=float)
    psd = np.ones_like(freqs)
    psd[freqs == 10] = 10

    assert individual_alpha_frequency(psd, freqs) == 10
