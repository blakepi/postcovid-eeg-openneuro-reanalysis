"""Validate the Phase 4B ds007823 modeling lock."""

# ruff: noqa: E501,I001,F401

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_semantics import load_ds007823_semantic_lock  # noqa: E402
from postcovid_eeg.modeling_lock import (  # noqa: E402
    load_modeling_lock,
    validate_modeling_lock,
    write_lock_validation_table,
)
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default="ds007823")
    args = parser.parse_args()
    if args.dataset != "ds007823":
        raise SystemExit("Phase 4B validates ds007823 only.")
    semantic_lock = load_ds007823_semantic_lock("config/ds007823_semantic_lock.yaml")
    modeling_lock = load_modeling_lock("config/ds007823_modeling_lock.yaml")
    warnings = validate_modeling_lock(modeling_lock, semantic_lock)
    table = write_lock_validation_table(
        modeling_lock,
        semantic_lock,
        warnings,
        "results/tables/phase4b_ds007823_lock_validation.csv",
    )
    provenance = make_provenance_record(
        "scripts/25_validate_modeling_lock.py",
        ["config/ds007823_semantic_lock.yaml", "config/ds007823_modeling_lock.yaml"],
        {"rows": len(table), "dataset": args.dataset, "inference_enabled": False},
    )
    write_provenance_json(provenance, resolve_project_path("results/logs/phase4b_lock_validation_provenance.json"))
    print("Phase 4B modeling lock validation passed; inference remains disabled.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
