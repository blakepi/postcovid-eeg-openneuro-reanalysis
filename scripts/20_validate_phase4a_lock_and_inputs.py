"""Validate Phase 4A lock, inputs, and no-inference boundaries."""

# ruff: noqa: E501,E712,I001,F401

from __future__ import annotations

import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_semantics import load_ds007823_semantic_lock  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402
from postcovid_eeg.qc_review import (  # noqa: E402
    Phase4AValidationError,
    phase4a_lock_validation_rows,
    validate_phase4a_boundaries,
    write_csv,
)

CONFIG_PATH = "config/ds007823_qc_review.yaml"


def _git(args: list[str]) -> str:
    result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, check=False)
    if result.returncode == 0 and result.stdout.strip():
        return result.stdout.strip()
    return "unavailable"


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    lock = load_ds007823_semantic_lock(config["inputs"]["semantic_lock"])
    input_exists = {
        key: resolve_project_path(value).exists()
        for key, value in config.get("inputs", {}).items()
        if isinstance(value, str)
    }
    validation = phase4a_lock_validation_rows(config, lock, input_exists=input_exists)
    error = ""
    try:
        validate_phase4a_boundaries(config, lock)
    except Phase4AValidationError as exc:
        error = str(exc)
        validation.loc[len(validation)] = {
            "check_name": "phase4a_boundary_validation",
            "status": "fail",
            "evidence": error,
            "notes": "Phase 4A must stop when inference or ds007605 permissions are enabled.",
        }
    else:
        validation.loc[len(validation)] = {
            "check_name": "phase4a_boundary_validation",
            "status": "pass",
            "evidence": "inference/ds007605/cross-dataset permissions are disabled",
            "notes": "QC/readiness review only.",
        }
    write_csv(validation, "results/tables/phase4a_ds007823_lock_and_environment_validation.csv")
    extra = {
        "cwd": str(ROOT),
        "git_branch": _git(["git", "branch", "--show-current"]),
        "git_commit": _git(["git", "rev-parse", "HEAD"]),
        "python_executable": sys.executable,
        "python_version": sys.version.split()[0],
        "platform": platform.platform(),
        "raw_files_touched": False,
        "validation_error": error,
    }
    provenance = make_provenance_record(
        "scripts/20_validate_phase4a_lock_and_inputs.py",
        [CONFIG_PATH, config["inputs"]["semantic_lock"]],
        extra,
    )
    write_provenance_json(provenance, resolve_project_path("results/logs/phase4a_environment_provenance.json"))
    write_provenance_json(provenance, resolve_project_path("results/logs/phase4a_lock_validation_provenance.json"))
    if error:
        print(error)
        return 1
    print("Phase 4A lock and input validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

