import numpy as np
import pytest

from postcovid_eeg.features import (
    bandpower_from_psd,
    compute_slowness_index_from_bandpowers,
    compute_theta_alpha_ratio_from_bandpowers,
    compute_theta_beta_ratio_from_bandpowers,
    relative_bandpower_from_psd,
    validate_frequency_bands,
)


def test_validate_frequency_bands_fails_clearly() -> None:
    with pytest.raises(ValueError):
        validate_frequency_bands({"bad": [8.0, 4.0]})


def test_bandpower_from_psd_is_positive() -> None:
    freqs = np.linspace(1, 40, 200)
    psd = np.ones_like(freqs)

    assert bandpower_from_psd(freqs, psd, 8, 13) > 0


def test_relative_bandpower_is_between_zero_and_one() -> None:
    freqs = np.linspace(1, 40, 200)
    psd = np.ones_like(freqs)

    value = relative_bandpower_from_psd(freqs, psd, (8, 13), (1, 40))

    assert 0 < value < 1


def test_ratio_helpers_are_correct() -> None:
    bandpowers = {"delta": 2.0, "theta": 2.0, "alpha": 4.0, "beta": 4.0}

    assert compute_slowness_index_from_bandpowers(bandpowers) == 0.5
    assert compute_theta_alpha_ratio_from_bandpowers(bandpowers) == 0.5
    assert compute_theta_beta_ratio_from_bandpowers(bandpowers) == 0.5
