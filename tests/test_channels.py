import pandas as pd

from postcovid_eeg.channels import (
    compute_common_channel_intersection,
    load_channel_names_from_channels_tsv,
    map_channels_to_regions,
    normalize_channel_name,
)


def test_normalize_channel_name() -> None:
    assert normalize_channel_name(" Fp1 ") == "FP1"


def test_load_channel_names_from_channels_tsv(tmp_path) -> None:
    path = tmp_path / "sub-01_task-rest_channels.tsv"
    path.write_text("name\ttype\nFz\tEEG\nCz\tEEG\n", encoding="utf-8")

    assert load_channel_names_from_channels_tsv(path) == ["Fz", "Cz"]


def test_map_channels_to_regions_handles_missing_channels() -> None:
    mapped = map_channels_to_regions(["Fz", "Cz"], {"frontal": ["Fz", "F3"], "posterior": ["Pz"]})

    assert mapped["frontal"] == ["FZ"]
    assert mapped["posterior"] == []


def test_compute_common_channel_intersection() -> None:
    summary = pd.DataFrame(
        {
            "dataset": ["ds007823", "ds007605"],
            "channel_names": ["Fz,Cz,Pz", "Fz,Cz,O1"],
        }
    )

    result = compute_common_channel_intersection(summary, {"midline": ["Fz", "Cz", "Pz"]})

    assert result["common_channels"] == ["CZ", "FZ"]
    assert result["regions"]["midline"] == ["CZ", "FZ"]
