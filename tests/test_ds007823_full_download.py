import pandas as pd

from postcovid_eeg.ds007823_full_download import (
    audit_ds007823_raw_scope,
    blocked_download_manifest,
)


def test_ds007823_scope_accepts_only_ds007823_paths() -> None:
    plan = pd.DataFrame(
        {
            "dataset": ["ds007823"],
            "relative_path": ["data/raw/ds007823/sub-CUCOV001/eeg/file.edf"],
            "raw_like": [True],
            "size_bytes": [100],
        }
    )

    audit = audit_ds007823_raw_scope(plan, max_total_raw_size_gb=1)

    assert audit["scope_safe"] is True
    assert audit["ds007605_rows"] == 0


def test_ds007605_paths_are_rejected_by_scope_audit() -> None:
    plan = pd.DataFrame(
        {
            "dataset": ["ds007823"],
            "relative_path": ["data/raw/ds007605/sub-x/eeg/file.vhdr"],
            "raw_like": [True],
            "size_bytes": [100],
        }
    )

    audit = audit_ds007823_raw_scope(plan, max_total_raw_size_gb=1)

    assert audit["scope_safe"] is False
    assert audit["ds007605_rows"] == 1


def test_size_cap_is_enforced_in_scope_audit() -> None:
    plan = pd.DataFrame(
        {
            "dataset": ["ds007823"],
            "relative_path": ["data/raw/ds007823/sub-x/eeg/file.edf"],
            "raw_like": [True],
            "size_bytes": [2 * 1024**3],
        }
    )

    assert audit_ds007823_raw_scope(plan, max_total_raw_size_gb=1)["scope_safe"] is False


def test_blocked_manifest_is_dataset_limited() -> None:
    manifest = blocked_download_manifest("pending")

    assert set(manifest["dataset"]) == {"ds007823"}
    assert manifest["planned_action"].iloc[0] == "blocked"
