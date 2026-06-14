"""Validation helpers for the Phase 0 preprocessing boundary."""

from __future__ import annotations


def assert_phase0_preprocessing_boundary(config: dict) -> None:
    """Ensure the config keeps raw EEG preprocessing outside Phase 0."""

    boundary = config.get("phase_0_boundary", config.get("boundary", {}))
    if boundary.get("run_raw_preprocessing_in_phase_0") is not False:
        raise ValueError("Phase 0 config must not allow raw EEG preprocessing.")
    if boundary.get("compute_subject_level_features_in_phase_0") is not False:
        raise ValueError("Phase 0 config must not allow subject-level feature computation.")
