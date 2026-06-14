"""Download or plan metadata-only OpenNeuro access."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import dataset_configs, load_config, resolve_project_path  # noqa: E402
from postcovid_eeg.openneuro_access import (  # noqa: E402
    build_metadata_download_manifest,
    download_openneuro_metadata,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default="all", help="Dataset accession or all.")
    parser.add_argument(
        "--dry-run", action="store_true", help="Write metadata download plans without executing."
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    config = load_config("datasets", ROOT / "config")
    datasets = dataset_configs(config)
    selected = sorted(datasets) if args.dataset == "all" else [args.dataset]
    unknown = set(selected) - set(datasets)
    if unknown:
        raise SystemExit(f"Unknown configured dataset(s): {', '.join(sorted(unknown))}")

    warnings = []
    tables_root = ROOT / "results" / "tables"
    logs_root = ROOT / "results" / "logs"
    tables_root.mkdir(parents=True, exist_ok=True)
    logs_root.mkdir(parents=True, exist_ok=True)
    for accession in selected:
        dataset = datasets[accession]
        output_dir = resolve_project_path(dataset["local_metadata_dir"])
        try:
            download_openneuro_metadata(
                accession,
                output_dir,
                snapshot=dataset.get("snapshot"),
                dry_run=args.dry_run,
            )
        except Exception as exc:
            warnings.append(f"{accession}: {exc}")
            print(f"Metadata download not completed for {accession}: {exc}")
        else:
            mode = "dry-run plan" if args.dry_run else "metadata download"
            print(f"{mode} completed for {accession}: {output_dir}")
        plan_path = output_dir / "metadata_download_plan.json"
        command_text = "metadata_download_plan.json not written"
        if plan_path.exists():
            command_text = plan_path.read_text(encoding="utf-8")
        (logs_root / f"{accession}_metadata_download_command.txt").write_text(
            command_text, encoding="utf-8"
        )
        manifest = build_metadata_download_manifest(accession, output_dir)
        manifest.to_csv(tables_root / f"{accession}_metadata_download_manifest.csv", index=False)
        dataset_provenance = make_provenance_record(
            "scripts/01_download_metadata.py",
            ["config/datasets.yaml"],
            {
                "dataset": accession,
                "dry_run": args.dry_run,
                "metadata_root": str(output_dir),
                "manifest_rows": len(manifest),
                "raw_like_files": int(manifest["is_raw_eeg_like"].sum())
                if "is_raw_eeg_like" in manifest
                else 0,
            },
        )
        write_provenance_json(
            dataset_provenance,
            logs_root / f"{accession}_metadata_download_provenance.json",
        )

    provenance = make_provenance_record(
        "scripts/01_download_metadata.py",
        ["config/datasets.yaml"],
        {"datasets": selected, "dry_run": args.dry_run, "warnings": warnings},
    )
    write_provenance_json(
        provenance, ROOT / "results" / "logs" / "metadata_download_provenance.json"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
