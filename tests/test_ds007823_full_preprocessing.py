from postcovid_eeg.ds007823_full_preprocessing import (
    compute_phase3b_clean_time_metrics,
    qc_status_from_metrics,
)


def test_phase3b_clean_time_reports_naive_and_effective_seconds() -> None:
    metrics = compute_phase3b_clean_time_metrics(
        [0, 2, 4],
        epoch_length_sec=4,
        condition_start_sec=0,
        condition_duration_sec=8,
        raw_duration_sec=20,
    )

    assert metrics["retained_epoch_seconds_naive"] == 12.0
    assert metrics["effective_clean_data_seconds"] == 8.0
    assert metrics["clean_seconds_sanity_pass"] is True


def test_qc_status_uses_effective_clean_seconds() -> None:
    assert (
        qc_status_from_metrics(
            effective_clean_data_seconds=80,
            bad_channel_fraction=0.0,
            rejected_epoch_fraction=0.1,
            condition_supported=True,
        )
        == "pass"
    )


def test_qc_status_fails_unsupported_condition() -> None:
    assert (
        qc_status_from_metrics(
            effective_clean_data_seconds=200,
            bad_channel_fraction=0.0,
            rejected_epoch_fraction=0.1,
            condition_supported=False,
        )
        == "insufficient_condition_duration"
    )
