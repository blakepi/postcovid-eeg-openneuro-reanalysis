import pandas as pd

from postcovid_eeg.raw_reading import failed_raw_summary, primary_raw_files_from_manifest


def test_failed_raw_summary_records_error() -> None:
    row = failed_raw_summary(
        dataset="ds",
        subject_id="sub-01",
        raw_path="sub-01/eeg/sub-01_task-test_eeg.vhdr",
        error="boom",
    )

    assert row["load_status"] == "failed"
    assert row["error"] == "boom"


def test_primary_raw_files_from_manifest_uses_downloaded_primary_rows() -> None:
    manifest = pd.DataFrame(
        {
            "local_path": ["a.vhdr", "a.eeg", "b.set"],
            "downloaded": [True, True, False],
        }
    )

    selected = primary_raw_files_from_manifest(manifest)

    assert selected["local_path"].tolist() == ["a.vhdr"]
