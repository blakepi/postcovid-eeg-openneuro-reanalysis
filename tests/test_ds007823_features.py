import mne
import numpy as np

from postcovid_eeg.ds007823_features import compute_ds007823_psd_features


def test_ds007823_feature_table_schema() -> None:
    data = np.random.default_rng(0).normal(0, 1e-6, size=(3, 400))
    info = mne.create_info(["Cz", "Pz", "O1"], sfreq=100, ch_types=["eeg"] * 3)
    raw = mne.io.RawArray(data, info, verbose="ERROR")
    epochs = mne.make_fixed_length_epochs(raw, duration=2, preload=True, verbose="ERROR")
    config = {
        "features": {"psd_method": "welch", "fmin": 1, "fmax": 40},
        "frequency_bands": {"theta": [4, 8], "alpha": [8, 13], "beta": [13, 30]},
        "candidate_regions": {"posterior": ["Pz", "O1"]},
    }

    features = compute_ds007823_psd_features(
        epochs,
        config=config,
        subject_id="sub-test",
        group_original="stratum",
        condition="eyes_closed",
        threshold_uv=150,
    )

    assert {"feature_name", "feature_value", "feature_status"} <= set(features.columns)
