"""Extract full-cohort ds007823 Phase 3B technical features."""

# ruff: noqa: E501,I001,F401

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.channels import normalize_channel_name  # noqa: E402
from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_full_preprocessing import process_subject_conditions  # noqa: E402
from postcovid_eeg.ds007823_semantics import (  # noqa: E402
    check_phase3b_permissions,
    load_ds007823_semantic_lock,
    semantic_lock_hash,
)
from postcovid_eeg.pilot_features import (  # noqa: E402
    aperiodic_exponent_proxy,
    compute_bandpowers,
    derive_smoke_features,
    individual_alpha_frequency,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def _config_hash(config: dict[str, Any]) -> str:
    payload = json.dumps(config, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:16]


def _region_picks(channel_names: list[str], region_channels: Any) -> list[int]:
    if region_channels == "all_eeg":
        return list(range(len(channel_names)))
    wanted = {normalize_channel_name(channel) for channel in region_channels}
    return [
        index
        for index, channel in enumerate(channel_names)
        if normalize_channel_name(channel) in wanted
    ]


def _feature_row(
    *,
    qc_row: pd.Series,
    region: str,
    channel_or_region: str,
    family: str,
    name: str,
    value: float,
    unit: str,
    n_epochs: int,
    freq_low: float | None,
    freq_high: float | None,
    feature_status: str,
    exclusion_reason: str,
    config_hash: str,
    lock_hash: str,
    notes: str,
) -> dict[str, Any]:
    return {
        "dataset": "ds007823",
        "subject_id": qc_row["subject_id"],
        "group_original": qc_row["group_original"],
        "group_harmonized": qc_row["group_harmonized"],
        "sex": qc_row["sex"],
        "condition": qc_row["condition"],
        "region": region,
        "channel_or_region": channel_or_region,
        "feature_family": family,
        "feature_name": name,
        "feature_value": value,
        "feature_unit": unit,
        "n_epochs_used": n_epochs,
        "effective_clean_data_seconds": qc_row["effective_clean_data_seconds"],
        "condition_duration_sec": qc_row["condition_duration_sec"],
        "qc_status": qc_row["qc_status"],
        "feature_status": feature_status,
        "feature_exclusion_reason": exclusion_reason,
        "preprocessing_config_hash": config_hash,
        "semantic_lock_hash": lock_hash,
        "freq_low_hz": freq_low,
        "freq_high_hz": freq_high,
        "notes": notes,
    }


def _compute_features_for_epochs(epochs, qc_row: pd.Series, config: dict[str, Any], lock_hash: str) -> list[dict[str, Any]]:
    feature_config = config["features"]
    spectrum = epochs.compute_psd(
        method=str(feature_config.get("psd_method", "welch")),
        fmin=float(feature_config.get("fmin", 1.0)),
        fmax=float(feature_config.get("fmax", 40.0)),
        verbose="ERROR",
    )
    psd = spectrum.get_data()
    freqs = spectrum.freqs
    rows: list[dict[str, Any]] = []
    config_hash = _config_hash(config)
    bands = config["frequency_bands"]
    regions = dict(config["regions"])
    regions["global"] = "all_eeg"
    for region, region_channels in regions.items():
        picks = _region_picks(list(epochs.ch_names), region_channels)
        if not picks:
            rows.append(
                _feature_row(
                    qc_row=qc_row,
                    region=region,
                    channel_or_region="",
                    family="region_availability",
                    name="region_channels_available",
                    value=np.nan,
                    unit="boolean",
                    n_epochs=len(epochs),
                    freq_low=None,
                    freq_high=None,
                    feature_status="failed",
                    exclusion_reason="no_region_channels",
                    config_hash=config_hash,
                    lock_hash=lock_hash,
                    notes="No configured channels available for this region.",
                )
            )
            continue
        channel_names = ",".join(np.array(epochs.ch_names)[picks])
        region_psd = psd[:, picks, :]
        powers = compute_bandpowers(region_psd, freqs, bands)
        total_power = float(np.nansum([value for value in powers.values() if np.isfinite(value)]))
        for band, value in powers.items():
            low, high = [float(x) for x in bands[band]]
            rows.append(
                _feature_row(
                    qc_row=qc_row,
                    region=region,
                    channel_or_region=channel_names,
                    family="absolute_log_bandpower",
                    name=f"log_{band}_power",
                    value=float(np.log10(value)) if value > 0 else np.nan,
                    unit="log10_power",
                    n_epochs=len(epochs),
                    freq_low=low,
                    freq_high=high,
                    feature_status="computed" if value > 0 and np.isfinite(value) else "failed",
                    exclusion_reason="" if value > 0 and np.isfinite(value) else "nonpositive_power",
                    config_hash=config_hash,
                    lock_hash=lock_hash,
                    notes="Technical feature only; no group inference.",
                )
            )
            relative = value / total_power if total_power and np.isfinite(value) else np.nan
            rows.append(
                _feature_row(
                    qc_row=qc_row,
                    region=region,
                    channel_or_region=channel_names,
                    family="relative_bandpower",
                    name=f"relative_{band}_power",
                    value=float(relative) if np.isfinite(relative) else np.nan,
                    unit="proportion",
                    n_epochs=len(epochs),
                    freq_low=low,
                    freq_high=high,
                    feature_status="computed" if np.isfinite(relative) else "failed",
                    exclusion_reason="" if np.isfinite(relative) else "invalid_relative_power",
                    config_hash=config_hash,
                    lock_hash=lock_hash,
                    notes="Technical feature only; no group inference.",
                )
            )
        for name, value in derive_smoke_features(powers).items():
            rows.append(
                _feature_row(
                    qc_row=qc_row,
                    region=region,
                    channel_or_region=channel_names,
                    family="spectral_ratio",
                    name=name,
                    value=value,
                    unit="ratio",
                    n_epochs=len(epochs),
                    freq_low=None,
                    freq_high=None,
                    feature_status="computed" if np.isfinite(value) else "failed",
                    exclusion_reason="" if np.isfinite(value) else "invalid_ratio",
                    config_hash=config_hash,
                    lock_hash=lock_hash,
                    notes="Technical feature only; no group inference.",
                )
            )
        if region in {"posterior", "occipital", "global"}:
            iaf = individual_alpha_frequency(region_psd, freqs)
            rows.append(
                _feature_row(
                    qc_row=qc_row,
                    region=region,
                    channel_or_region=channel_names,
                    family="individual_alpha_frequency",
                    name="individual_alpha_frequency",
                    value=iaf,
                    unit="Hz",
                    n_epochs=len(epochs),
                    freq_low=8.0,
                    freq_high=13.0,
                    feature_status="computed" if np.isfinite(iaf) else "failed",
                    exclusion_reason="" if np.isfinite(iaf) else "no_alpha_peak",
                    config_hash=config_hash,
                    lock_hash=lock_hash,
                    notes="Alpha peak technical readiness only.",
                )
            )
        exponent = aperiodic_exponent_proxy(region_psd, freqs)
        rows.append(
            _feature_row(
                qc_row=qc_row,
                region=region,
                channel_or_region=channel_names,
                family="aperiodic_proxy",
                name="aperiodic_exponent_proxy",
                value=exponent,
                unit="proxy_exponent",
                n_epochs=len(epochs),
                freq_low=2.0,
                freq_high=40.0,
                feature_status="aperiodic_readiness_only" if np.isfinite(exponent) else "failed",
                exclusion_reason="" if np.isfinite(exponent) else "aperiodic_proxy_failed",
                config_hash=config_hash,
                lock_hash=lock_hash,
                notes="Log-log slope proxy; not promoted to final specparam model.",
            )
        )
    return rows


def main() -> int:
    config = load_yaml(ROOT / "config" / "ds007823_full_preprocessing.yaml")
    lock = load_ds007823_semantic_lock()
    check_phase3b_permissions(lock, "feature_extraction")
    qc = pd.read_csv(resolve_project_path(config["outputs"]["full_preprocessing_qc"]))
    raw_audit = pd.read_csv(resolve_project_path(config["outputs"]["full_raw_reading_audit"]))
    pass_qc = qc[qc["qc_status"].astype(str) == "pass"].copy()
    raw_lookup = raw_audit.set_index("subject_id", drop=False)
    rows: list[dict[str, Any]] = []
    lock_hash = semantic_lock_hash(lock)
    for subject_id, subject_qc in pass_qc.groupby("subject_id", sort=False):
        raw_row = raw_lookup.loc[str(subject_id)]
        raw_file = Path(str(raw_row["raw_file"]))
        events_path = raw_file.with_name(raw_file.name.replace("_eeg.edf", "_events.tsv"))
        _, epochs_by_condition = process_subject_conditions(
            raw_file=raw_file,
            raw_root=config["paths"]["raw_root"],
            events_path=events_path,
            subject_id=str(subject_id),
            group_original=str(raw_row["group_original"]),
            group_harmonized=str(raw_row["group_harmonized"]),
            sex=str(raw_row["sex"]),
            semantic_lock=lock,
            config=config,
            return_epochs=True,
        )
        for _, qc_row in subject_qc.iterrows():
            condition = str(qc_row["condition"])
            epochs = epochs_by_condition.get(condition)
            if epochs is None or len(epochs) == 0:
                continue
            rows.extend(_compute_features_for_epochs(epochs, qc_row, config, lock_hash))
    features = pd.DataFrame(rows)
    output = resolve_project_path(config["outputs"]["full_feature_table_csv"])
    output.parent.mkdir(parents=True, exist_ok=True)
    features.to_csv(output, index=False)
    try:
        features.to_parquet(resolve_project_path(config["outputs"]["feature_table_parquet"]), index=False)
    except Exception:
        pass
    missingness = (
        features.groupby(["feature_family", "feature_name"], dropna=False)
        .agg(rows=("feature_status", "size"), missing_rows=("feature_value", lambda x: int(pd.isna(x).sum())))
        .reset_index()
        if not features.empty
        else pd.DataFrame(columns=["feature_family", "feature_name", "rows", "missing_rows"])
    )
    readiness = (
        features.groupby(["condition", "region", "feature_family"], dropna=False)
        .agg(rows=("feature_status", "size"), computed_or_ready=("feature_status", lambda x: int(x.isin(["computed", "aperiodic_readiness_only"]).sum())))
        .reset_index()
        if not features.empty
        else pd.DataFrame(columns=["condition", "region", "feature_family", "rows", "computed_or_ready"])
    )
    missingness.to_csv(resolve_project_path(config["outputs"]["full_feature_missingness"]), index=False)
    readiness.to_csv(resolve_project_path(config["outputs"]["full_feature_readiness"]), index=False)
    report = resolve_project_path("results/reports/phase3b_ds007823_full_feature_extraction_report.md")
    report.parent.mkdir(parents=True, exist_ok=True)
    families = sorted(features["feature_family"].dropna().unique().tolist()) if not features.empty else []
    regions = sorted(features["region"].dropna().unique().tolist()) if not features.empty else []
    report.write_text(
        "# Phase 3B ds007823 Full Feature Extraction Report\n\n"
        "Technical feature extraction only; no inferential statistics or scientific EEG claims.\n\n"
        f"- Feature rows: {len(features)}\n"
        f"- Feature families: {families}\n"
        f"- Regions: {regions}\n"
        f"- QC-pass condition rows used: {len(pass_qc)}\n"
        "- Aperiodic outputs are readiness/proxy values unless separately approved later.\n",
        encoding="utf-8",
    )
    provenance = make_provenance_record(
        "scripts/17_extract_ds007823_full_features.py",
        ["config/ds007823_full_preprocessing.yaml", "config/ds007823_semantic_lock.yaml"],
        {"feature_rows": len(features), "qc_pass_rows": len(pass_qc), "families": families},
    )
    write_provenance_json(
        provenance,
        resolve_project_path("results/logs/phase3b_ds007823_full_feature_extraction_provenance.json"),
    )
    print(f"Feature rows: {len(features)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

