"""Plan or execute ds007823-only Phase 3B full raw downloads."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_full_download import (  # noqa: E402
    audit_ds007823_raw_scope,
    blocked_download_manifest,
    execute_ds007823_full_download,
    plan_ds007823_full_download,
    require_download_allowed,
    write_ds007823_raw_manifest,
)
from postcovid_eeg.ds007823_semantics import (  # noqa: E402
    SemanticLockError,
    load_ds007823_semantic_lock,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Write plan without downloading.")
    parser.add_argument("--execute", action="store_true", help="Download exact approved files.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.dry_run and args.execute:
        raise SystemExit("Choose only one of --dry-run or --execute.")
    if not args.dry_run and not args.execute:
        raise SystemExit("Choose --dry-run or --execute.")

    config = load_yaml(ROOT / "config" / "ds007823_full_preprocessing.yaml")
    lock = load_ds007823_semantic_lock()
    output = config["outputs"]["raw_download_manifest"]
    try:
        require_download_allowed(lock)
        plan = plan_ds007823_full_download(config)
        manifest = execute_ds007823_full_download(plan, semantic_lock=lock, execute=args.execute)
        exit_code = 0
    except SemanticLockError as exc:
        manifest = blocked_download_manifest(str(exc))
        exit_code = 1 if args.execute else 0

    write_ds007823_raw_manifest(manifest, output)
    audit = audit_ds007823_raw_scope(manifest)
    provenance = make_provenance_record(
        "scripts/13_download_ds007823_full_raw.py",
        ["config/ds007823_full_preprocessing.yaml", "config/ds007823_semantic_lock.yaml"],
        {"execute": bool(args.execute), "audit": audit, "exit_code": exit_code},
    )
    write_provenance_json(
        provenance,
        resolve_project_path("results/logs/phase3b_ds007823_raw_download_provenance.json"),
    )
    print(f"Phase 3B ds007823 raw manifest written: {resolve_project_path(output)}")
    if exit_code:
        print("Full raw download blocked by semantic lock.")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
