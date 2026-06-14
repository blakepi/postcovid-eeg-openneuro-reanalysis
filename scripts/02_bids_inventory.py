"""Build BIDS metadata inventories from local dataset directories."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.bids_inventory import (  # noqa: E402
    find_dataset_root,
    list_bids_files,
    summarize_channels,
    summarize_eeg_sidecars,
    summarize_events,
    summarize_subjects,
    summarize_tasks_runs,
    write_inventory_outputs,
)
from postcovid_eeg.config import dataset_configs, load_config  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default="all", help="Dataset accession or all.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    config = load_config("datasets", ROOT / "config")
    datasets = dataset_configs(config)
    selected = sorted(datasets) if args.dataset == "all" else [args.dataset]
    unknown = set(selected) - set(datasets)
    if unknown:
        raise SystemExit(f"Unknown configured dataset(s): {', '.join(sorted(unknown))}")

    for accession in selected:
        root = find_dataset_root(accession, config)
        if not root.exists() or not any(root.rglob("*")):
            print(
                f"No local metadata found for {accession}. "
                f"Run scripts/01_download_metadata.py --dataset {accession}."
            )
            continue
        inventory = {
            "accession": accession,
            "dataset_root": root,
            "file_manifest": list_bids_files(root),
            "subjects_summary": summarize_subjects(root),
            "eeg_sidecars": summarize_eeg_sidecars(root),
            "channels_summary": summarize_channels(root),
            "events_summary": summarize_events(root),
            "tasks_runs_summary": summarize_tasks_runs(root),
        }
        write_inventory_outputs(inventory, ROOT / "results")
        print(f"Inventory written for {accession}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
