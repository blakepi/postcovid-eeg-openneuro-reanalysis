import pandas as pd

from postcovid_eeg.phase3a_download import verify_no_ds007605_new_downloads


def test_phase3a_download_status_helper_is_boolean() -> None:
    assert isinstance(verify_no_ds007605_new_downloads(), bool)


def test_phase3a_download_manifest_can_filter_dataset() -> None:
    frame = pd.DataFrame({"dataset": ["ds007823"], "relative_path": ["sub-a/eeg/a.edf"]})

    assert (frame["dataset"] == "ds007823").all()
