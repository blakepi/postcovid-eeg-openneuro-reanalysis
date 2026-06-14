# ruff: noqa: E501

import pandas as pd

from postcovid_eeg.phase5a_dataset import (
    audit_phase5a_analysis_dataset,
    build_phase5a_analysis_dataset,
    build_phase5a_wide_dataset,
)


def _config() -> dict:
    return {
        "allowed_conditions": {"eyes_closed": {"allow_models": True, "role": "primary"}, "eyes_open": {"allow_models": True, "role": "secondary_exploratory"}, "recovery": {"allow_models": False, "role": "deferred"}},
        "features": {
            "include_statuses": ["computed"],
            "exclude_feature_name_patterns": ["aperiodic", "proxy", "epochs_available"],
            "primary_rules": {"theta": {"feature_names": ["relative_theta_power"], "regions": ["frontal"]}},
            "secondary_rules": {"classical_bandpower": {"feature_families": ["absolute_log_bandpower", "relative_bandpower"]}},
        },
    }


def _candidate() -> pd.DataFrame:
    base = {"feature_status": "computed", "feature_readiness_status": "ready_for_later_modeling_review", "subject_condition_readiness_status": "ready_for_later_modeling_review", "group_harmonized": "covid", "group_original": "Covid", "sex": "F", "effective_clean_data_seconds": 100, "condition_duration_sec": 120, "rejected_epoch_fraction": 0.1, "bad_channel_fraction": 0.0, "n_eeg_channels": 21}
    return pd.DataFrame(
        [
            {**base, "dataset": "ds007823", "subject_id": "sub-1", "condition": "eyes_closed", "feature_family": "relative_bandpower", "feature_name": "relative_theta_power", "region": "frontal", "feature_value": 1.0},
            {**base, "dataset": "ds007823", "subject_id": "sub-2", "condition": "eyes_open", "feature_family": "absolute_log_bandpower", "feature_name": "log_beta_power", "region": "central", "feature_value": 2.0},
            {**base, "dataset": "ds007823", "subject_id": "sub-3", "condition": "recovery", "feature_family": "relative_bandpower", "feature_name": "relative_theta_power", "region": "frontal", "feature_value": 3.0},
            {**base, "dataset": "ds007823", "subject_id": "sub-4", "condition": "eyes_closed", "feature_family": "aperiodic_proxy", "feature_name": "aperiodic_exponent_proxy", "region": "frontal", "feature_value": 4.0},
            {**base, "dataset": "ds007605", "subject_id": "sub-5", "condition": "eyes_closed", "feature_family": "relative_bandpower", "feature_name": "relative_theta_power", "region": "frontal", "feature_value": 5.0},
        ]
    )


def test_phase5a_dataset_includes_approved_conditions_and_excludes_forbidden_scope() -> None:
    dataset = build_phase5a_analysis_dataset(_candidate(), _config())

    assert dataset["subject_id"].tolist() == ["sub-1", "sub-2"]
    assert set(dataset["dataset"]) == {"ds007823"}
    assert set(dataset["condition"]) == {"eyes_closed", "eyes_open"}
    assert set(dataset["condition_role"]) == {"primary", "secondary_exploratory"}


def test_phase5a_dataset_audit_and_wide_dataset() -> None:
    dataset = build_phase5a_analysis_dataset(_candidate(), _config())
    wide = build_phase5a_wide_dataset(dataset)
    audit = audit_phase5a_analysis_dataset(dataset, _candidate())

    assert len(wide) == 2
    assert audit[audit["check_name"] == "no_recovery"].iloc[0]["status"] == "pass"
    assert audit[audit["check_name"] == "eyes_open_sample_warning"].iloc[0]["status"] == "warn"
