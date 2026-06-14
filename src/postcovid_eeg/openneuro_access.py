"""Metadata-first OpenNeuro access helpers."""

from __future__ import annotations

import fnmatch
import importlib.util
import json
import shutil
import sys
import urllib.request
from collections.abc import Iterable
from pathlib import Path

import pandas as pd

from postcovid_eeg.utils import ensure_parent, find_project_root

RAW_EEG_EXTENSIONS = (
    ".edf",
    ".bdf",
    ".set",
    ".fdt",
    ".vhdr",
    ".vmrk",
    ".eeg",
    ".fif",
    ".cdt",
    ".dat",
    ".mat",
    ".h5",
    ".hdf5",
    ".npy",
    ".npz",
)


def build_metadata_include_patterns() -> list[str]:
    """Return the Phase 0 metadata-sidecar allowlist."""

    return [
        "dataset_description.json",
        "README",
        "README.*",
        "CHANGES",
        "CHANGES.*",
        "participants.tsv",
        "participants.json",
        "datacite.yml",
        "phenotype/**",
        "sub-*/ses-*/*scans.tsv",
        "sub-*/*scans.tsv",
        "sub-*/eeg/*_channels.tsv",
        "sub-*/ses-*/eeg/*_channels.tsv",
        "sub-*/eeg/*_events.tsv",
        "sub-*/ses-*/eeg/*_events.tsv",
        "sub-*/eeg/*_eeg.json",
        "sub-*/ses-*/eeg/*_eeg.json",
        "sub-*/eeg/*_electrodes.tsv",
        "sub-*/ses-*/eeg/*_electrodes.tsv",
        "sub-*/eeg/*_coordsystem.json",
        "sub-*/ses-*/eeg/*_coordsystem.json",
        "sub-*/ses.tsv",
        "sub-*/sub-*_sessions.tsv",
        "task-*.json",
    ]


def normalize_bids_path(path: str | Path) -> str:
    """Normalize path separators for BIDS pattern matching."""

    return str(path).replace("\\", "/").lstrip("/")


def is_raw_eeg_path(path: str | Path, raw_extensions: Iterable[str] = RAW_EEG_EXTENSIONS) -> bool:
    """Return True when a relative path looks like raw EEG data."""

    normalized = normalize_bids_path(path).lower()
    return any(normalized.endswith(extension) for extension in raw_extensions)


def matches_metadata_allowlist(
    path: str | Path,
    allow_patterns: Iterable[str] | None = None,
) -> bool:
    """Return True when a BIDS relative path matches metadata-sidecar patterns."""

    normalized = normalize_bids_path(path)
    return any(
        fnmatch.fnmatch(normalized, pattern)
        for pattern in (allow_patterns or build_metadata_include_patterns())
    )


def query_openneuro_file_index(accession: str, snapshot: str | None = None) -> dict[str, object]:
    """Query OpenNeuro metadata and return file records without downloading data."""

    try:
        from openneuro import _download as openneuro_download
    except Exception as exc:  # pragma: no cover - environment dependent
        raise RuntimeError("openneuro-py is not importable in the active environment.") from exc

    snapshot_data = openneuro_download._get_download_metadata(
        dataset_id=accession,
        tag=snapshot,
        max_retries=3,
    )
    records = []
    for file_record in snapshot_data.files:
        records.append(
            {
                "filename": normalize_bids_path(file_record.filename),
                "urls": list(file_record.urls),
                "size": int(file_record.size),
                "id": file_record.id,
            }
        )
    return {"snapshot_id": snapshot_data.id, "files": records}


def select_metadata_records(file_index: dict[str, object]) -> list[dict[str, object]]:
    """Select exact metadata files from an OpenNeuro file index."""

    selected = []
    for record in file_index["files"]:
        filename = str(record["filename"])
        if is_raw_eeg_path(filename):
            continue
        if matches_metadata_allowlist(filename):
            selected.append(record)
    return selected


def _write_download_instructions(
    accession: str, output_dir: Path, reason: str, command: list[str]
) -> Path:
    root = find_project_root()
    path = ensure_parent(root / "results" / "logs" / "openneuro_download_instructions.txt")
    with path.open("a", encoding="utf-8") as handle:
        handle.write(f"# {accession}\n\n")
        handle.write(f"Reason metadata download was not executed: {reason}\n\n")
        handle.write("Planned metadata-only command:\n\n")
        handle.write(" ".join(command) + "\n\n")
        handle.write(f"Target metadata directory: {output_dir}\n\n")
        handle.write("Do not run a full raw EEG download during Phase 0.\n\n")
    return path


def check_openneuro_tooling() -> dict[str, str | bool | None]:
    """Report available OpenNeuro-related tooling."""

    venv_cli = Path(sys.executable).with_name("openneuro-py.exe")
    module_available = importlib.util.find_spec("openneuro") is not None
    return {
        "openneuro_py_cli": shutil.which("openneuro-py")
        or (str(venv_cli) if venv_cli.exists() else None),
        "openneuro_module": module_available,
        "openneuro_module_command": f"{sys.executable} -m openneuro"
        if module_available
        else None,
        "openneuro_cli": shutil.which("openneuro"),
        "git": shutil.which("git"),
        "datalad": shutil.which("datalad"),
    }


def _metadata_command(accession: str, output_dir: Path, snapshot: str | None) -> list[str]:
    command = [
        sys.executable,
        "-m",
        "openneuro",
        "download",
        f"--dataset={accession}",
        f"--target-dir={output_dir}",
    ]
    if snapshot:
        command.append(f"--tag={snapshot}")
    for pattern in build_metadata_include_patterns():
        if is_raw_eeg_path(pattern):
            raise ValueError(f"Raw EEG include pattern is not allowed in Phase 0: {pattern}")
        command.append(f"--include={pattern}")
    for extension in RAW_EEG_EXTENSIONS:
        command.append(f"--exclude=**/*{extension}")
    return command


def download_openneuro_metadata(
    accession: str,
    output_dir: Path,
    snapshot: str | None = None,
    dry_run: bool = False,
) -> None:
    """Attempt metadata-only OpenNeuro download without targeting raw EEG files."""

    output_dir.mkdir(parents=True, exist_ok=True)
    command = _metadata_command(accession, output_dir, snapshot)
    file_index = query_openneuro_file_index(accession, snapshot)
    selected_records = select_metadata_records(file_index)
    manifest = ensure_parent(output_dir / "metadata_download_plan.json")
    manifest.write_text(
        json.dumps(
            {
                "accession": accession,
                "snapshot": snapshot,
                "snapshot_id": file_index["snapshot_id"],
                "dry_run": dry_run,
                "method": "openneuro_metadata_index_exact_url_download",
                "command": command,
                "include_patterns": build_metadata_include_patterns(),
                "selected_file_count": len(selected_records),
                "selected_files": [record["filename"] for record in selected_records],
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )

    if dry_run:
        _write_download_instructions(accession, output_dir, "dry-run requested", command)
        return

    if not selected_records:
        _write_download_instructions(
            accession,
            output_dir,
            "OpenNeuro metadata query returned no files matching the Phase 1 allowlist",
            command,
        )
        raise RuntimeError("No OpenNeuro metadata records matched the Phase 1 allowlist.")

    for record in selected_records:
        filename = str(record["filename"])
        if is_raw_eeg_path(filename):
            raise RuntimeError(f"Refusing to download raw-like file: {filename}")
        target = output_dir / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        expected_size = int(record["size"])
        if target.exists() and target.stat().st_size == expected_size:
            continue
        urls = record.get("urls", [])
        if not urls:
            raise RuntimeError(f"No download URL available for metadata file: {filename}")
        urllib.request.urlretrieve(str(urls[0]), target)


def build_metadata_download_manifest(accession: str, dataset_root: Path) -> pd.DataFrame:
    """Build an audit manifest for downloaded metadata files."""

    rows = []
    if not dataset_root.exists():
        return pd.DataFrame(
            columns=[
                "dataset",
                "relative_path",
                "suffix",
                "size_bytes",
                "modified_time",
                "is_allowed_metadata_type",
                "is_raw_eeg_like",
            ]
        )

    for path in sorted(dataset_root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(dataset_root).as_posix()
        rows.append(
            {
                "dataset": accession,
                "relative_path": relative,
                "suffix": path.suffix.lower(),
                "size_bytes": path.stat().st_size,
                "modified_time": pd.Timestamp(path.stat().st_mtime, unit="s").isoformat(),
                "is_allowed_metadata_type": matches_metadata_allowlist(relative),
                "is_raw_eeg_like": is_raw_eeg_path(relative),
            }
        )
    return pd.DataFrame(rows)


def build_download_plan(
    accession: str, target_dir: str | Path, includes: Iterable[str] | None = None
) -> dict[str, object]:
    """Compatibility helper returning a metadata-only command plan."""

    patterns = list(includes or build_metadata_include_patterns())
    for pattern in patterns:
        if is_raw_eeg_path(pattern):
            raise ValueError(f"Raw EEG include pattern is not allowed in Phase 0: {pattern}")
    command = [
        sys.executable,
        "-m",
        "openneuro",
        "download",
        f"--dataset={accession}",
        f"--target-dir={Path(target_dir)}",
    ]
    for pattern in patterns:
        command.append(f"--include={pattern}")
    for extension in RAW_EEG_EXTENSIONS:
        command.append(f"--exclude=**/*{extension}")
    return {
        "accession": accession,
        "target_dir": str(target_dir),
        "includes": patterns,
        "command": command,
    }
