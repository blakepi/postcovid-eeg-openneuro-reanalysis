"""Provenance records for generated Phase 0 artifacts."""

from __future__ import annotations

import json
import platform
import subprocess
import sys
from datetime import UTC, datetime
from importlib import metadata
from pathlib import Path
from typing import Any

from postcovid_eeg.utils import ensure_parent, find_project_root

DEFAULT_PACKAGES = [
    "numpy",
    "pandas",
    "scipy",
    "statsmodels",
    "matplotlib",
    "PyYAML",
    "tqdm",
    "joblib",
    "mne",
    "mne-bids",
    "pybids",
    "openneuro-py",
]


def get_git_commit() -> str | None:
    """Return the current git commit hash, or None when unavailable."""

    try:
        root = find_project_root()
    except FileNotFoundError:
        root = Path.cwd()
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    commit = result.stdout.strip()
    return commit or None


def get_python_version() -> str:
    """Return the active Python version and implementation."""

    return f"{platform.python_implementation()} {sys.version.split()[0]}"


def get_package_versions(packages: list[str]) -> dict[str, str | None]:
    """Return installed package versions without failing on missing packages."""

    versions: dict[str, str | None] = {}
    for package in packages:
        try:
            versions[package] = metadata.version(package)
        except metadata.PackageNotFoundError:
            versions[package] = None
    return versions


def make_provenance_record(
    script_name: str,
    config_paths: list[str],
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Create a serializable provenance record for a generated artifact."""

    record: dict[str, Any] = {
        "timestamp_utc": datetime.now(UTC)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z"),
        "script_name": script_name,
        "git_commit": get_git_commit(),
        "python_version": get_python_version(),
        "package_versions": get_package_versions(DEFAULT_PACKAGES),
        "config_paths": config_paths,
    }
    if extra:
        record["extra"] = extra
    return record


def write_provenance_json(record: dict[str, Any], output_path: str | Path) -> None:
    """Write a provenance JSON document."""

    output = ensure_parent(output_path)
    with output.open("w", encoding="utf-8") as handle:
        json.dump(record, handle, indent=2, sort_keys=True)
        handle.write("\n")


def build_provenance(
    *,
    command: str | None = None,
    config_path: str | Path | None = None,
    dataset_accessions: list[str] | None = None,
    extra: dict[str, Any] | None = None,
    **_: Any,
) -> dict[str, Any]:
    """Compatibility wrapper for the first scaffold."""

    config_paths = [str(config_path)] if config_path is not None else []
    merged_extra = dict(extra or {})
    if command:
        merged_extra["command"] = command
    if dataset_accessions:
        merged_extra["dataset_accessions"] = dataset_accessions
    return make_provenance_record(command or "unknown", config_paths, merged_extra)


def write_provenance(path: str | Path, provenance: dict[str, Any]) -> Path:
    """Compatibility wrapper returning the written path."""

    write_provenance_json(provenance, path)
    return Path(path)


def write_sidecar(output_path: str | Path, provenance: dict[str, Any]) -> Path:
    """Write a .provenance.json sidecar next to an output file."""

    target = Path(f"{output_path}.provenance.json")
    write_provenance_json(provenance, target)
    return target
