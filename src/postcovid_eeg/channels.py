"""Channel-name utilities for planned common-channel harmonization."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

import pandas as pd


def normalize_channel_name(name: str) -> str:
    """Normalize a channel name for conservative matching."""

    return str(name).strip().upper().replace(" ", "").replace(".", "")


def load_channel_names_from_channels_tsv(path: Path) -> list[str]:
    """Load channel names from a BIDS *_channels.tsv file."""

    frame = pd.read_csv(path, sep="\t", dtype="string")
    if "name" not in frame.columns:
        return []
    return [str(value) for value in frame["name"].dropna()]


def compute_common_channel_intersection(
    channel_summaries: pd.DataFrame, candidate_groups: dict
) -> dict:
    """Compute observed common channels and candidate region availability."""

    if channel_summaries.empty or "dataset" not in channel_summaries.columns:
        return {"common_channels": [], "regions": {}, "datasets": []}

    dataset_channels: dict[str, set[str]] = {}
    for dataset, group in channel_summaries.groupby("dataset"):
        names: set[str] = set()
        for column in ["channel_name", "name", "channel_names"]:
            if column not in group.columns:
                continue
            for value in group[column].dropna():
                if column == "channel_names":
                    names.update(
                        normalize_channel_name(item) for item in str(value).split(",") if item
                    )
                else:
                    names.add(normalize_channel_name(str(value)))
        dataset_channels[str(dataset)] = names

    common = sorted(set.intersection(*dataset_channels.values())) if dataset_channels else []
    return {
        "datasets": sorted(dataset_channels),
        "common_channels": common,
        "regions": map_channels_to_regions(common, candidate_groups),
    }


def map_channels_to_regions(channel_names: list[str], region_config: dict) -> dict[str, list[str]]:
    """Map available channels to configured candidate regions."""

    available = {normalize_channel_name(name) for name in channel_names}
    mapped: dict[str, list[str]] = {}
    for region, names in region_config.items():
        mapped[region] = sorted(available & {normalize_channel_name(name) for name in names})
    return mapped


def normalize_channels(channels: Iterable[str]) -> list[str]:
    """Normalize and de-duplicate channels while preserving sorted order."""

    return sorted({normalize_channel_name(channel) for channel in channels if str(channel).strip()})


def common_channels(*channel_lists: Iterable[str]) -> list[str]:
    """Return normalized channel names present in every supplied list."""

    normalized_sets = [set(normalize_channels(channels)) for channels in channel_lists]
    if not normalized_sets:
        return []
    return sorted(set.intersection(*normalized_sets))


def missing_channels(channels: Iterable[str], required: Iterable[str]) -> list[str]:
    """Return normalized required channels absent from a channel list."""

    return sorted(set(normalize_channels(required)) - set(normalize_channels(channels)))


def channels_for_region(channels: Iterable[str], region: str) -> list[str]:
    """Compatibility helper for common 10-20 regions."""

    standard = {
        "frontal": ["FP1", "FP2", "F3", "F4", "F7", "F8", "FZ"],
        "central": ["C3", "C4", "CZ"],
        "posterior": ["P3", "P4", "PZ", "O1", "O2", "OZ"],
    }
    if region not in standard:
        raise KeyError(f"Unknown channel region: {region}")
    return map_channels_to_regions(normalize_channels(channels), {region: standard[region]})[region]
