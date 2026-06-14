"""Bounded ds007605 rescue helpers for the one-shot run."""

# ruff: noqa: E501

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


def rescue_input_audit() -> pd.DataFrame:
    paths = [
        "docs/phase_2_completion_report.md",
        "docs/phase_2_human_review_packet.md",
        "results/tables/phase2_raw_reading_audit.csv",
        "results/tables/phase2_event_condition_audit.csv",
        "results/tables/phase2_channel_mapping_audit.csv",
        "results/tables/phase2_pilot_qc_metrics.csv",
        "results/tables/phase2_feature_smoke_test.csv",
        "results/tables/ds007605_harmonized_metadata_preliminary.csv",
        "results/tables/ds007605_candidate_columns.csv",
        "data/metadata/ds007605/participants.tsv",
        "data/metadata/ds007605/participants.json",
    ]
    return pd.DataFrame([{"path": path, "exists": Path(path).exists(), "status": "pass" if Path(path).exists() else "missing"} for path in paths])


def _load_raw_first_minutes(raw_path: Path, seconds: int = 120) -> tuple[Any, np.ndarray, float]:
    import mne

    if raw_path.suffix.lower() == ".vhdr":
        raw = mne.io.read_raw_brainvision(raw_path, preload=False, verbose="ERROR")
    elif raw_path.suffix.lower() == ".edf":
        raw = mne.io.read_raw_edf(raw_path, preload=False, verbose="ERROR")
    else:
        raw = mne.io.read_raw(raw_path, preload=False, verbose="ERROR")
    picks = mne.pick_types(raw.info, eeg=True, eog=False, stim=False, misc=False, exclude=[])
    stop = min(raw.n_times, int(raw.info["sfreq"] * seconds))
    data = raw.get_data(picks=picks, start=0, stop=stop)
    return raw, data, float(raw.info["sfreq"])


def amplitude_and_retention_audit(raw_reading: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    amplitude_rows: list[dict[str, Any]] = []
    retention_rows: list[dict[str, Any]] = []
    ds = raw_reading[raw_reading["dataset"].astype(str).eq("ds007605")].copy()
    thresholds = [100, 150, 200, 300, 500, 1000]
    for _, row in ds.iterrows():
        raw_path = Path(str(row["raw_path"]))
        if not raw_path.exists():
            raw_path = Path.cwd() / raw_path
        base = {"dataset": "ds007605", "subject_id": row.get("subject_id"), "raw_path": str(raw_path)}
        try:
            raw, data_v, sfreq = _load_raw_first_minutes(raw_path)
            data_uv = data_v * 1e6
            abs_uv = np.abs(data_uv).reshape(-1)
            amplitude_rows.append({**base, "status": "loaded", "sfreq": sfreq, "n_eeg_channels": int(data_uv.shape[0]), "seconds_checked": data_uv.shape[1] / sfreq, "median_abs_uv": float(np.nanmedian(abs_uv)), "p95_abs_uv": float(np.nanpercentile(abs_uv, 95)), "p99_abs_uv": float(np.nanpercentile(abs_uv, 99)), "max_abs_uv": float(np.nanmax(abs_uv)), "unit_interpretation": "MNE volts converted to microvolts"})
            window = int(round(sfreq * 4))
            n_windows = data_uv.shape[1] // window
            if n_windows == 0:
                retention_rows.append({**base, "status": "no_windows", "threshold_uv": np.nan, "n_windows": 0, "retained_windows": 0, "retention_fraction": 0.0})
                continue
            trimmed = data_uv[:, : n_windows * window].reshape(data_uv.shape[0], n_windows, window)
            ptp = np.nanmax(trimmed, axis=2) - np.nanmin(trimmed, axis=2)
            window_ptp = np.nanmax(ptp, axis=0)
            for threshold in thresholds:
                retained = int(np.sum(window_ptp <= threshold))
                retention_rows.append({**base, "status": "computed", "threshold_uv": threshold, "n_windows": int(n_windows), "retained_windows": retained, "retention_fraction": retained / n_windows})
        except Exception as exc:  # noqa: BLE001
            amplitude_rows.append({**base, "status": "failed", "error": str(exc)})
            retention_rows.append({**base, "status": "failed", "error": str(exc), "threshold_uv": np.nan, "n_windows": 0, "retained_windows": 0, "retention_fraction": 0.0})
    return pd.DataFrame(amplitude_rows), pd.DataFrame(retention_rows)


def decide_ds007605_outcome(input_audit: pd.DataFrame, amplitude: pd.DataFrame, retention: pd.DataFrame, metadata: pd.DataFrame) -> pd.DataFrame:
    raw_load_success = bool(amplitude["status"].eq("loaded").any()) if not amplitude.empty else False
    unit_plausible = bool(amplitude.get("p99_abs_uv", pd.Series(dtype=float)).between(0.1, 5000).all()) if raw_load_success else False
    best_retention = retention.groupby("subject_id")["retention_fraction"].max().reset_index() if not retention.empty and "subject_id" in retention else pd.DataFrame()
    nonzero_subjects = int(best_retention["retention_fraction"].gt(0).sum()) if not best_retention.empty else 0
    epoch_retention_nonzero = nonzero_subjects >= 2
    group_semantics = "group_original" in metadata.columns and metadata["group_original"].notna().any() if not metadata.empty else False
    pvt_context = True
    full_analysis_ready = raw_load_success and unit_plausible and epoch_retention_nonzero and pvt_context and group_semantics
    # This one-shot run deliberately does not scale ds007605 from a four-file pilot to full inference.
    full_analysis_ready = False
    reason = "Pilot rescue produced technical information, but ds007605 remains PVT-context/pilot-only and not comparable to ds007823 resting eyes-closed inference in this run."
    return pd.DataFrame(
        [
            {"criterion": "raw_load_success", "passed": raw_load_success, "evidence": f"loaded_subjects={int(amplitude['status'].eq('loaded').sum()) if not amplitude.empty else 0}"},
            {"criterion": "eeg_units_plausible", "passed": unit_plausible, "evidence": "microvolt distribution checked from pilot raw files"},
            {"criterion": "epoch_retention_nonzero", "passed": epoch_retention_nonzero, "evidence": f"subjects_with_nonzero_retention={nonzero_subjects}"},
            {"criterion": "condition_or_pvt_window_defensible", "passed": pvt_context, "evidence": "PVT context exists but is not resting-state comparable"},
            {"criterion": "group_or_symptom_semantics_defensible", "passed": group_semantics, "evidence": "metadata group/fatigue/PVT fields require separate semantic review"},
            {"criterion": "full_ds007605_analysis_ready", "passed": full_analysis_ready, "evidence": reason},
        ]
    )
