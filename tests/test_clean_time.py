import pytest

from postcovid_eeg.clean_time import (
    compute_effective_clean_seconds_from_epochs,
    compute_unique_interval_duration,
    merge_time_intervals,
    validate_clean_seconds,
)


def test_non_overlapping_intervals_sum_normally() -> None:
    assert compute_unique_interval_duration([(0, 2), (3, 5)]) == 4.0


def test_overlapping_intervals_are_not_double_counted() -> None:
    assert merge_time_intervals([(0, 4), (2, 6), (8, 9)]) == [(0.0, 6.0), (8.0, 9.0)]
    assert compute_unique_interval_duration([(0, 4), (2, 6), (8, 9)]) == 7.0


def test_retained_epochs_clip_to_condition_boundaries() -> None:
    effective = compute_effective_clean_seconds_from_epochs(
        [-1, 0, 2, 4],
        epoch_length_sec=4,
        condition_start_sec=0,
        condition_end_sec=6,
    )

    assert effective == 6.0


def test_effective_clean_seconds_cannot_exceed_condition_duration() -> None:
    with pytest.raises(ValueError, match="condition_duration"):
        validate_clean_seconds(
            effective_clean_data_seconds=12,
            condition_duration_sec=10,
            raw_duration_sec=20,
            tolerance_sec=1,
        )


def test_invalid_intervals_raise_clear_errors() -> None:
    with pytest.raises(ValueError, match="greater than start"):
        merge_time_intervals([(2, 2)])
