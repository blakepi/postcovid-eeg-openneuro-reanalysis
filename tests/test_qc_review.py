# ruff: noqa: E501

import pandas as pd
import pytest

from postcovid_eeg.qc_review import (
    Phase4AValidationError,
    validate_clean_time_invariants,
    validate_phase4a_boundaries,
)


def _qc_row(**updates: object) -> dict[str, object]:
    row = {
        "dataset": "ds007823",
        "subject_id": "sub-test",
        "condition": "eyes_closed",
        "effective_clean_data_seconds": 60.0,
        "condition_duration_sec": 120.0,
        "raw_duration_sec": 300.0,
        "retained_epoch_seconds_naive": 100.0,
    }
    row.update(updates)
    return row


def _config() -> dict:
    return {
        "inputs": {"semantic_lock": "config/ds007823_semantic_lock.yaml"},
        "permissions": {
            "allow_inferential_statistics": False,
            "allow_group_effect_estimation": False,
            "allow_feature_group_comparison": False,
            "allow_ds007605_processing": False,
            "allow_cross_dataset_analysis": False,
        },
    }


def _lock() -> dict:
    return {
        "status": "human_approved",
        "phase3b_permissions": {
            "allow_inferential_statistics": False,
            "allow_ds007605_processing": False,
            "allow_cross_dataset_convergence": False,
        },
    }


def test_effective_clean_seconds_cannot_exceed_condition_duration() -> None:
    audit = validate_clean_time_invariants(pd.DataFrame([_qc_row(effective_clean_data_seconds=130.0)]))

    assert not bool(audit.loc[0, "effective_lte_condition_duration"])
    assert not bool(audit.loc[0, "invariant_pass"])


def test_effective_clean_seconds_cannot_exceed_raw_duration() -> None:
    audit = validate_clean_time_invariants(
        pd.DataFrame([_qc_row(effective_clean_data_seconds=310.0, condition_duration_sec=400.0)])
    )

    assert not bool(audit.loc[0, "effective_lte_raw_duration"])
    assert not bool(audit.loc[0, "invariant_pass"])


def test_negative_clean_seconds_fail() -> None:
    audit = validate_clean_time_invariants(pd.DataFrame([_qc_row(effective_clean_data_seconds=-1.0)]))

    assert not bool(audit.loc[0, "effective_nonnegative"])
    assert not bool(audit.loc[0, "invariant_pass"])


def test_naive_overlapped_seconds_are_not_official_metric() -> None:
    audit = validate_clean_time_invariants(
        pd.DataFrame([_qc_row(effective_clean_data_seconds=60.0, retained_epoch_seconds_naive=180.0)])
    )

    assert bool(audit.loc[0, "invariant_pass"])
    assert audit.loc[0, "official_clean_time_metric"] == "effective_clean_data_seconds"


def test_phase4a_stops_if_inferential_statistics_enabled() -> None:
    config = _config()
    config["permissions"]["allow_inferential_statistics"] = True

    with pytest.raises(Phase4AValidationError, match="allow_inferential_statistics"):
        validate_phase4a_boundaries(config, _lock())


def test_phase4a_stops_if_semantic_lock_not_human_approved() -> None:
    lock = _lock()
    lock["status"] = "pending_human_review"

    with pytest.raises(Phase4AValidationError, match="human_approved"):
        validate_phase4a_boundaries(_config(), lock)


def test_phase4a_stops_if_ds007605_input_is_passed() -> None:
    config = _config()
    config["inputs"]["raw"] = "data/raw/ds007605/sub-test.vhdr"

    with pytest.raises(Phase4AValidationError, match="ds007605"):
        validate_phase4a_boundaries(config, _lock())

