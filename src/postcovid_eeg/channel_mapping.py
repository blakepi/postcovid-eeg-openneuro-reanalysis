"""Raw-level channel mapping checks for Phase 2."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from postcovid_eeg.channels import normalize_channel_name


def normalize_raw_channel_names(channel_names: list[str]) -> list[str]:
    """Normalize raw channel names for conservative comparison."""

    return [normalize_channel_name(channel) for channel in channel_names]


def _metadata_channels_for_raw(raw_path: Path) -> set[str]:
    channels_path = raw_path.with_name(raw_path.name.replace(raw_path.suffix, "_channels.tsv"))
    if not channels_path.exists():
        return set()
    frame = pd.read_csv(channels_path, sep="\t", dtype="string")
    if "name" not in frame:
        return set()
    return {normalize_channel_name(str(value)) for value in frame["name"].dropna()}


def _region_for_channel(channel: str, candidate_groups: dict[str, list[str]]) -> str:
    normalized = normalize_channel_name(channel)
    for region, channels in candidate_groups.items():
        if normalized in {normalize_channel_name(candidate) for candidate in channels}:
            return region
    return ""


def map_raw_channels_to_regions(
    channel_names: list[str],
    candidate_groups: dict[str, list[str]],
) -> dict[str, str]:
    """Map raw channels to configured candidate 10-20 regions when exact names match."""

    return {channel: _region_for_channel(channel, candidate_groups) for channel in channel_names}


def compare_raw_channels_to_metadata(
    *,
    dataset: str,
    subject_id: str,
    raw_path: str | Path,
    channel_names: list[str],
    channel_types: list[str],
    candidate_groups: dict[str, list[str]],
) -> pd.DataFrame:
    """Build a channel-mapping audit table for one raw file."""

    raw_file = Path(raw_path)
    metadata_channels = _metadata_channels_for_raw(raw_file)
    rows = []
    for name, channel_type in zip(channel_names, channel_types, strict=False):
        normalized = normalize_channel_name(name)
        region = _region_for_channel(name, candidate_groups)
        present = normalized in metadata_channels if metadata_channels else False
        exact_1020 = bool(region)
        if exact_1020 and present:
            confidence = "high"
        elif exact_1020:
            confidence = "medium_raw_name_match_only"
        elif channel_type == "eeg":
            confidence = "low_requires_montage_or_alias_review"
        else:
            confidence = "not_eeg"
        rows.append(
            {
                "dataset": dataset,
                "subject_id": subject_id,
                "raw_channel_name": name,
                "normalized_channel_name": normalized,
                "channel_type": channel_type,
                "present_in_channels_tsv": present,
                "candidate_1020_match": exact_1020,
                "candidate_region": region,
                "mapping_confidence": confidence,
                "notes": "Exact-name mapping only; questionable aliases are not forced.",
            }
        )
    return pd.DataFrame(rows)


def infer_common_channel_candidates(channel_audit: pd.DataFrame) -> dict[str, Any]:
    """Infer provisional common raw-channel names across datasets."""

    if channel_audit.empty:
        return {"common_channels": [], "status": "unsupported", "notes": "No audit rows."}
    eligible = channel_audit[
        (channel_audit["channel_type"] == "eeg")
        & (channel_audit["mapping_confidence"].isin(["high", "medium_raw_name_match_only"]))
    ]
    by_dataset = {
        dataset: set(group["normalized_channel_name"].dropna().astype(str))
        for dataset, group in eligible.groupby("dataset")
    }
    if len(by_dataset) < 2:
        return {
            "common_channels": [],
            "status": "requires_more_raw_pilot",
            "notes": "Fewer than two datasets had eligible EEG channel mappings.",
        }
    common = sorted(set.intersection(*by_dataset.values()))
    status = "supported" if common else "requires_human_review"
    return {
        "common_channels": common,
        "status": status,
        "notes": "Provisional exact-name common set; montage-based review may expand it.",
    }


def write_channel_mapping_audit(frame: pd.DataFrame, output_path: str | Path) -> Path:
    """Write channel audit rows."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False)
    return path
