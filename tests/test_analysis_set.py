# ruff: noqa: E501

import pandas as pd

from postcovid_eeg.analysis_set import (
    filter_model_candidate_rows,
    freeze_analysis_table,
    merge_feature_and_qc_tables,
)


def _tables() -> dict[str, pd.DataFrame]:
    analytic = pd.DataFrame(
        [
            {"dataset": "ds007823", "subject_id": "sub-1", "condition": "eyes_closed", "region": "frontal", "feature_family": "relative_bandpower", "feature_name": "relative_theta_power", "feature_status": "computed", "feature_readiness_status": "ready_for_later_modeling_review", "candidate_for_later_modeling_review": True},
            {"dataset": "ds007823", "subject_id": "sub-1", "condition": "eyes_closed", "region": "frontal", "feature_family": "aperiodic_proxy", "feature_name": "aperiodic_exponent_proxy", "feature_status": "aperiodic_readiness_only", "feature_readiness_status": "proxy_only_do_not_model_yet", "candidate_for_later_modeling_review": False},
            {"dataset": "ds007823", "subject_id": "sub-2", "condition": "eyes_open", "region": "central", "feature_family": "relative_bandpower", "feature_name": "relative_theta_power", "feature_status": "computed", "feature_readiness_status": "ready_for_later_modeling_review", "candidate_for_later_modeling_review": False},
            {"dataset": "ds007823", "subject_id": "sub-3", "condition": "recovery", "region": "central", "feature_family": "relative_bandpower", "feature_name": "relative_theta_power", "feature_status": "computed", "feature_readiness_status": "ready_for_later_modeling_review", "candidate_for_later_modeling_review": True},
        ]
    )
    feature_table = analytic.assign(feature_value=[1.0, 2.0, 3.0, 4.0])
    qc = pd.DataFrame(
        [
            {"dataset": "ds007823", "subject_id": "sub-1", "condition": "eyes_closed", "rejected_epoch_fraction": 0.1, "bad_channel_fraction": 0.0, "n_eeg_channels": 21},
            {"dataset": "ds007823", "subject_id": "sub-2", "condition": "eyes_open", "rejected_epoch_fraction": 0.2, "bad_channel_fraction": 0.0, "n_eeg_channels": 21},
            {"dataset": "ds007823", "subject_id": "sub-3", "condition": "recovery", "rejected_epoch_fraction": 0.2, "bad_channel_fraction": 0.0, "n_eeg_channels": 21},
        ]
    )
    return {"analytic_readiness": analytic, "feature_table": feature_table, "preprocessing_qc": qc}


def test_analysis_set_excludes_recovery_proxy_and_insufficient_qc_rows() -> None:
    merged = merge_feature_and_qc_tables(_tables())
    candidate = filter_model_candidate_rows(merged)

    assert candidate["condition"].tolist() == ["eyes_closed"]
    assert "aperiodic_proxy" not in candidate["feature_family"].tolist()


def test_freeze_analysis_table_adds_hashes_and_deterministic_ids() -> None:
    merged = merge_feature_and_qc_tables(_tables())
    candidate = filter_model_candidate_rows(merged)
    frozen = freeze_analysis_table(
        candidate,
        semantic_lock_hash="semantic",
        modeling_lock_hash="modeling",
        input_hashes={"source": "hash"},
    )

    assert frozen.loc[0, "semantic_lock_hash"] == "semantic"
    assert frozen.loc[0, "modeling_lock_hash"] == "modeling"
    assert frozen.loc[0, "input_hash_source"] == "hash"
    assert not bool(frozen.loc[0, "allowed_for_inference_now"])
    assert frozen["analysis_set_id"].is_unique
