# ruff: noqa: E501

import pandas as pd

from postcovid_eeg.feature_readiness import (
    audit_feature_duplicates,
    audit_feature_missingness,
    make_feature_readiness_table,
)
from postcovid_eeg.readiness import assign_feature_readiness_status


def _feature_table() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "dataset": "ds007823",
                "subject_id": "sub-1",
                "condition": "eyes_closed",
                "region": "global",
                "feature_family": "absolute_log_bandpower",
                "feature_name": "log_alpha_power",
                "feature_value": 1.0,
                "feature_status": "computed",
                "n_epochs_used": 10,
                "effective_clean_data_seconds": 80.0,
            },
            {
                "dataset": "ds007823",
                "subject_id": "sub-1",
                "condition": "eyes_closed",
                "region": "global",
                "feature_family": "aperiodic_proxy",
                "feature_name": "aperiodic_exponent_proxy",
                "feature_value": 1.2,
                "feature_status": "aperiodic_readiness_only",
                "n_epochs_used": 10,
                "effective_clean_data_seconds": 80.0,
            },
            {
                "dataset": "ds007823",
                "subject_id": "sub-2",
                "condition": "eyes_open",
                "region": "global",
                "feature_family": "relative_bandpower",
                "feature_name": "relative_alpha_power",
                "feature_value": None,
                "feature_status": "computed",
                "n_epochs_used": 8,
                "effective_clean_data_seconds": 70.0,
            },
        ]
    )


def test_final_bandpower_features_classify_as_ready_when_present() -> None:
    status = assign_feature_readiness_status(
        feature_family="absolute_log_bandpower",
        feature_status="computed",
        missing_rows=0,
    )

    assert status == "ready_for_later_modeling_review"


def test_aperiodic_proxy_classifies_as_proxy_only() -> None:
    readiness = make_feature_readiness_table(_feature_table())
    proxy = readiness[readiness["feature_family"] == "aperiodic_proxy"].iloc[0]

    assert proxy["feature_readiness_status"] == "proxy_only_do_not_model_yet"


def test_duplicate_rows_are_detected() -> None:
    table = pd.concat([_feature_table(), _feature_table().iloc[[0]]], ignore_index=True)
    duplicates = audit_feature_duplicates(table)

    assert len(duplicates) == 1
    assert duplicates.loc[0, "duplicate_rows"] == 2


def test_missing_feature_rows_are_summarized() -> None:
    missingness = audit_feature_missingness(_feature_table())

    assert missingness["missing_feature_values"].sum() == 1


def test_no_group_effect_computation_function_is_exposed() -> None:
    import postcovid_eeg.feature_readiness as module

    forbidden = [name for name in dir(module) if "group_effect" in name or "p_value" in name]
    assert forbidden == []



def test_phase4b_feature_missingness_and_range_summaries() -> None:
    import pandas as pd

    from postcovid_eeg.feature_readiness import (
        summarize_feature_missingness,
        summarize_feature_ranges_pooled,
    )

    frame = pd.DataFrame(
        {
            "condition": ["eyes_closed", "eyes_closed"],
            "region": ["frontal", "frontal"],
            "feature_family": ["relative_bandpower", "relative_bandpower"],
            "feature_name": ["relative_theta_power", "relative_theta_power"],
            "subject_id": ["sub-1", "sub-2"],
            "feature_value": [1.0, None],
            "group_harmonized": ["control", "covid"],
        }
    )

    missingness = summarize_feature_missingness(frame)
    ranges = summarize_feature_ranges_pooled(frame)

    assert missingness.loc[0, "missing_values"] == 1
    assert ranges.loc[0, "pooled_min"] == 1.0
    assert "group_harmonized" not in missingness.columns


def test_phase4b_feature_family_classification() -> None:
    import pandas as pd

    from postcovid_eeg.feature_readiness import classify_feature_family_readiness

    frame = pd.DataFrame(
        {
            "condition": ["eyes_closed", "eyes_open"],
            "region": ["frontal", "frontal"],
            "feature_family": ["relative_bandpower", "relative_bandpower"],
            "feature_name": ["relative_theta_power", "relative_theta_power"],
            "subject_id": ["sub-1", "sub-2"],
            "feature_value": [1.0, 1.1],
        }
    )

    classified = classify_feature_family_readiness(frame)

    assert "phase5_primary_candidate" in classified["phase5_feature_readiness_status"].tolist()
    assert "phase5_secondary_candidate" in classified["phase5_feature_readiness_status"].tolist()
