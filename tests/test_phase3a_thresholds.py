from postcovid_eeg.phase3a_thresholds import (
    recommend_primary_threshold_without_group_effects,
    summarize_threshold_sensitivity,
)


def test_threshold_summary_and_recommendation() -> None:
    rows = [
        {
            "amplitude_rejection_uv": 150,
            "condition": "eyes_closed",
            "subject_id": "s1",
            "clean_data_seconds": 120,
            "rejected_epoch_fraction": 0.1,
            "qc_status": "pass",
        }
    ]

    summary = summarize_threshold_sensitivity(rows)
    recommendation = recommend_primary_threshold_without_group_effects(summary, 150)

    assert not summary.empty
    assert recommendation["recommended_threshold_uv"] == 150
