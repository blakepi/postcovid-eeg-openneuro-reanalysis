"""Plan or execute ds007823-only Phase 3A raw pilot downloads."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.phase3a_download import (  # noqa: E402
    execute_phase3a_ds007823_download,
    plan_phase3a_ds007823_download,
    verify_no_ds007605_new_downloads,
    write_phase3a_download_manifest,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Write plan without downloading.")
    parser.add_argument("--execute", action="store_true", help="Download exact selected files.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.dry_run and args.execute:
        raise SystemExit("Choose only one of --dry-run or --execute.")
    execute = bool(args.execute)
    config = load_yaml(ROOT / "config" / "phase3a_ds007823.yaml")
    plan = plan_phase3a_ds007823_download(config)
    downloaded = execute_phase3a_ds007823_download(plan, execute=execute)
    output = write_phase3a_download_manifest(downloaded, config, execute=execute)
    ds007605_ok = verify_no_ds007605_new_downloads()
    provenance = make_provenance_record(
        "scripts/13_phase3a_download_ds007823.py",
        ["config/phase3a_ds007823.yaml"],
        {
            "execute": execute,
            "manifest_rows": len(downloaded),
            "raw_like_rows": int(downloaded["raw_like"].sum()),
            "selected_file_size_gb": float(downloaded["size_bytes"].sum() / 1024**3),
            "ds007605_untouched": ds007605_ok,
        },
    )
    write_provenance_json(
        provenance,
        resolve_project_path("results/logs/phase3a_ds007823_raw_download_provenance.json"),
    )
    mode = "executed" if execute else "dry-run planned"
    print(f"Phase 3A ds007823 raw download {mode}: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
