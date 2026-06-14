import mne
import numpy as np

from postcovid_eeg.pilot_preprocessing import make_pilot_preprocessed_epochs, qc_status


def test_make_pilot_preprocessed_epochs_with_synthetic_raw() -> None:
    sfreq = 100
    data = np.random.default_rng(0).normal(0, 1e-6, size=(2, sfreq * 12))
    info = mne.create_info(["Cz", "Pz"], sfreq=sfreq, ch_types=["eeg", "eeg"])
    raw = mne.io.RawArray(data, info, verbose="ERROR")
    config = {
        "pilot_preprocessing": {
            "epoch_length_sec": 2,
            "epoch_overlap": 0,
            "bandpass_hz": {"low": 1, "high": 30},
            "resample_hz": 100,
            "amplitude_rejection_uv": {"eeg": 150},
            "min_clean_data_sec_smoke_test": 4,
        }
    }

    _, metrics = make_pilot_preprocessed_epochs(raw, config)

    assert metrics["retained_epochs"] > 0
    assert qc_status(metrics, config) == "smoke_test_pass"
