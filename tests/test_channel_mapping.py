import pandas as pd

from postcovid_eeg.channel_mapping import (
    infer_common_channel_candidates,
    map_raw_channels_to_regions,
    normalize_raw_channel_names,
)


def test_normalize_raw_channel_names() -> None:
    assert normalize_raw_channel_names([" Fp1 ", "Cz."]) == ["FP1", "CZ"]


def test_map_raw_channels_to_regions_exact_only() -> None:
    mapped = map_raw_channels_to_regions(["Fp1", "X1"], {"frontal": ["Fp1"]})

    assert mapped["Fp1"] == "frontal"
    assert mapped["X1"] == ""


def test_infer_common_channel_candidates() -> None:
    audit = pd.DataFrame(
        {
            "dataset": ["a", "b"],
            "channel_type": ["eeg", "eeg"],
            "mapping_confidence": ["high", "high"],
            "normalized_channel_name": ["CZ", "CZ"],
        }
    )

    common = infer_common_channel_candidates(audit)

    assert common["common_channels"] == ["CZ"]
