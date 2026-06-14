import pandas as pd
import pytest

from postcovid_eeg.raw_download import (
    _is_required_selected_file,
    enforce_download_cap,
    is_primary_raw_file,
    subject_from_path,
)


def test_subject_from_path_extracts_bids_subject() -> None:
    assert subject_from_path("sub-001/eeg/sub-001_task-rest_eeg.vhdr") == "sub-001"


def test_required_file_filters_to_selected_subjects() -> None:
    selected = {"sub-001"}

    assert _is_required_selected_file("sub-001/eeg/sub-001_task-rest_eeg.vhdr", selected)
    assert not _is_required_selected_file("sub-002/eeg/sub-002_task-rest_eeg.vhdr", selected)


def test_brainvision_primary_file_detection() -> None:
    assert is_primary_raw_file("sub-001_task-rest_eeg.vhdr")
    assert not is_primary_raw_file("sub-001_task-rest_eeg.eeg")


def test_download_cap_enforced() -> None:
    frame = pd.DataFrame({"size_bytes": [11 * 1024**3]})

    with pytest.raises(RuntimeError):
        enforce_download_cap(frame, max_total_size_gb=10)
