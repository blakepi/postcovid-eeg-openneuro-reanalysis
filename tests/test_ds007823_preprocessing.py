import mne
import numpy as np

from postcovid_eeg.ds007823_preprocessing import (
    detect_ds007823_bad_channels,
    prepare_ds007823_raw_for_preprocessing,
)


def test_prepare_ds007823_raw_keeps_eeg_only() -> None:
    data = np.random.default_rng(0).normal(0, 1e-6, size=(2, 1000))
    info = mne.create_info(["Cz", "EOG"], sfreq=100, ch_types=["eeg", "eog"])
    raw = mne.io.RawArray(data, info, verbose="ERROR")
    config = {
        "preprocessing": {
            "bandpass_hz": {"low": 1, "high": 30},
            "resample_hz": 100,
            "reference": "common_average",
        }
    }

    prepared = prepare_ds007823_raw_for_preprocessing(raw, config)

    assert prepared.ch_names == ["Cz"]


def test_detect_bad_channels_flags_flat_channel() -> None:
    data = np.vstack([np.zeros(1000), np.ones(1000) * 1e-6])
    info = mne.create_info(["Flat", "Ok"], sfreq=100, ch_types=["eeg", "eeg"])
    raw = mne.io.RawArray(data, info, verbose="ERROR")

    bad = detect_ds007823_bad_channels(
        raw,
        flat_channel_std_uv_threshold=0.5,
        high_amplitude_channel_uv_threshold=500,
    )

    assert "Flat" in bad
