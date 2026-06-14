"""Clean-time accounting utilities for overlapping EEG epochs."""

from __future__ import annotations

from collections.abc import Iterable, Sequence

TimeInterval = tuple[float, float]


def _as_interval(interval: Sequence[float]) -> TimeInterval:
    if len(interval) != 2:
        raise ValueError(f"Interval must have exactly two values: {interval}")
    start = float(interval[0])
    end = float(interval[1])
    if end <= start:
        raise ValueError(f"Interval end must be greater than start: {interval}")
    return start, end


def merge_time_intervals(
    intervals: Iterable[Sequence[float]],
    *,
    clip_start: float | None = None,
    clip_end: float | None = None,
) -> list[TimeInterval]:
    """Merge intervals and optionally clip them to a condition boundary."""

    if clip_start is not None and clip_end is not None and float(clip_end) <= float(clip_start):
        raise ValueError("clip_end must be greater than clip_start.")

    normalized: list[TimeInterval] = []
    for interval in intervals:
        start, end = _as_interval(interval)
        if clip_start is not None:
            start = max(start, float(clip_start))
        if clip_end is not None:
            end = min(end, float(clip_end))
        if end <= start:
            continue
        normalized.append((start, end))

    if not normalized:
        return []

    normalized.sort(key=lambda item: (item[0], item[1]))
    merged = [normalized[0]]
    for start, end in normalized[1:]:
        current_start, current_end = merged[-1]
        if start <= current_end:
            merged[-1] = (current_start, max(current_end, end))
        else:
            merged.append((start, end))
    return merged


def compute_unique_interval_duration(intervals: Iterable[Sequence[float]]) -> float:
    """Return the summed duration after merging overlapping intervals."""

    return float(sum(end - start for start, end in merge_time_intervals(intervals)))


def compute_effective_clean_seconds_from_epochs(
    retained_epoch_onsets: Iterable[float],
    *,
    epoch_length_sec: float,
    condition_start_sec: float = 0.0,
    condition_end_sec: float | None = None,
) -> float:
    """Compute unique retained time coverage from retained epoch starts."""

    epoch_length = float(epoch_length_sec)
    if epoch_length <= 0:
        raise ValueError("epoch_length_sec must be positive.")
    start = float(condition_start_sec)
    end = None if condition_end_sec is None else float(condition_end_sec)
    if end is not None and end <= start:
        raise ValueError("condition_end_sec must be greater than condition_start_sec.")
    intervals = [(float(onset), float(onset) + epoch_length) for onset in retained_epoch_onsets]
    clipped = merge_time_intervals(intervals, clip_start=start, clip_end=end)
    return compute_unique_interval_duration(clipped)


def validate_clean_seconds(
    *,
    effective_clean_data_seconds: float,
    condition_duration_sec: float,
    raw_duration_sec: float | None = None,
    tolerance_sec: float = 1.0,
) -> bool:
    """Validate that effective clean seconds do not exceed available time."""

    effective = float(effective_clean_data_seconds)
    condition_duration = float(condition_duration_sec)
    tolerance = float(tolerance_sec)
    if effective < 0:
        raise ValueError("effective_clean_data_seconds must be non-negative.")
    if condition_duration < 0:
        raise ValueError("condition_duration_sec must be non-negative.")
    if effective > condition_duration + tolerance:
        raise ValueError(
            "effective_clean_data_seconds exceeds condition_duration_sec "
            f"({effective} > {condition_duration} + {tolerance})."
        )
    if raw_duration_sec is not None:
        raw_duration = float(raw_duration_sec)
        if raw_duration < 0:
            raise ValueError("raw_duration_sec must be non-negative.")
        if effective > raw_duration + tolerance:
            raise ValueError(
                "effective_clean_data_seconds exceeds raw_duration_sec "
                f"({effective} > {raw_duration} + {tolerance})."
            )
    return True
