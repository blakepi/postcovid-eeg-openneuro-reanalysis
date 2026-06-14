"""BIDS inventory utilities that inspect metadata and paths without loading raw EEG."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pandas as pd

from postcovid_eeg.config import dataset_configs, resolve_project_path
from postcovid_eeg.openneuro_access import is_raw_eeg_path, matches_metadata_allowlist
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json
from postcovid_eeg.reporting import write_markdown_table
from postcovid_eeg.utils import ensure_parent


def find_dataset_root(accession: str, config: dict[str, Any]) -> Path:
    """Find the local metadata root for a configured dataset."""

    datasets = dataset_configs(config.get("datasets", config))
    if accession not in datasets:
        raise KeyError(f"Unknown dataset accession: {accession}")
    return resolve_project_path(datasets[accession]["local_metadata_dir"])


def read_dataset_description(dataset_root: Path) -> dict[str, Any]:
    """Read dataset_description.json when present."""

    path = dataset_root / "dataset_description.json"
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def list_bids_files(dataset_root: Path) -> pd.DataFrame:
    """Return a file manifest for a BIDS-like directory."""

    columns = ["relative_path", "suffix", "kind", "size_bytes"]
    if not dataset_root.exists():
        return pd.DataFrame(columns=columns)

    rows = []
    for path in sorted(dataset_root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(dataset_root).as_posix()
        kind = (
            "metadata"
            if matches_metadata_allowlist(relative)
            else "raw_eeg"
            if is_raw_eeg_path(relative)
            else "other"
        )
        rows.append(
            {
                "relative_path": relative,
                "suffix": path.suffix.lower(),
                "kind": kind,
                "size_bytes": path.stat().st_size,
            }
        )
    return pd.DataFrame(rows, columns=columns)


def summarize_subjects(dataset_root: Path) -> pd.DataFrame:
    """Summarize participants.tsv without assuming specific columns beyond participant_id."""

    path = dataset_root / "participants.tsv"
    if not path.exists():
        return pd.DataFrame(
            [{"status": "missing", "path": "participants.tsv", "n_subjects": 0, "columns": ""}]
        )

    frame = pd.read_csv(path, sep="\t", dtype="string")
    return pd.DataFrame(
        [
            {
                "status": "present",
                "path": "participants.tsv",
                "n_subjects": len(frame),
                "columns": ",".join(frame.columns),
                "has_participant_id": "participant_id" in frame.columns,
            }
        ]
    )


def summarize_eeg_sidecars(dataset_root: Path) -> pd.DataFrame:
    """Summarize *_eeg.json sidecars."""

    rows = []
    for path in sorted(dataset_root.rglob("*_eeg.json")) if dataset_root.exists() else []:
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            payload = {}
        rows.append(
            {
                "relative_path": path.relative_to(dataset_root).as_posix(),
                "task": _entity(path.name, "task"),
                "sampling_frequency": payload.get("SamplingFrequency"),
                "eeg_reference": payload.get("EEGReference"),
                "recording_type": payload.get("RecordingType"),
                "metadata_keys": ",".join(sorted(payload)),
            }
        )
    return pd.DataFrame(
        rows,
        columns=[
            "relative_path",
            "task",
            "sampling_frequency",
            "eeg_reference",
            "recording_type",
            "metadata_keys",
        ],
    )


def summarize_channels(dataset_root: Path) -> pd.DataFrame:
    """Summarize *_channels.tsv files."""

    rows = []
    for path in sorted(dataset_root.rglob("*_channels.tsv")) if dataset_root.exists() else []:
        frame = pd.read_csv(path, sep="\t", dtype="string")
        names = frame["name"].dropna().astype(str).tolist() if "name" in frame.columns else []
        rows.append(
            {
                "relative_path": path.relative_to(dataset_root).as_posix(),
                "task": _entity(path.name, "task"),
                "n_channels": len(frame),
                "n_named_channels": len(names),
                "channel_names": ",".join(names),
                "channel_types": _unique_join(frame, "type"),
                "status_values": _unique_join(frame, "status"),
            }
        )
    return pd.DataFrame(
        rows,
        columns=[
            "relative_path",
            "task",
            "n_channels",
            "n_named_channels",
            "channel_names",
            "channel_types",
            "status_values",
        ],
    )


def summarize_events(dataset_root: Path) -> pd.DataFrame:
    """Summarize *_events.tsv files."""

    rows = []
    for path in sorted(dataset_root.rglob("*_events.tsv")) if dataset_root.exists() else []:
        frame = pd.read_csv(path, sep="\t", dtype="string")
        rows.append(
            {
                "relative_path": path.relative_to(dataset_root).as_posix(),
                "task": _entity(path.name, "task"),
                "n_events": len(frame),
                "columns": ",".join(frame.columns),
                "trial_type_values": _unique_join(frame, "trial_type"),
                "type_values": _unique_join(frame, "type"),
                "value_values": _unique_join(frame, "value"),
                "has_onset": "onset" in frame.columns,
                "has_duration": "duration" in frame.columns,
            }
        )
    return pd.DataFrame(
        rows,
        columns=[
            "relative_path",
            "task",
            "n_events",
            "columns",
            "trial_type_values",
            "type_values",
            "value_values",
            "has_onset",
            "has_duration",
        ],
    )


def summarize_tasks_runs(dataset_root: Path) -> pd.DataFrame:
    """Summarize observed BIDS task/run labels from EEG metadata and raw file names."""

    rows = []
    for path in sorted(dataset_root.rglob("*")) if dataset_root.exists() else []:
        if not path.is_file():
            continue
        relative = path.relative_to(dataset_root).as_posix()
        if "/eeg/" not in f"/{relative}" and not relative.startswith("eeg/"):
            continue
        rows.append(
            {
                "relative_path": relative,
                "subject": _entity(path.name, "sub"),
                "session": _entity(path.name, "ses"),
                "task": _entity(path.name, "task"),
                "run": _entity(path.name, "run"),
                "suffix": path.suffix.lower(),
                "kind": "raw_eeg" if is_raw_eeg_path(relative) else "metadata",
            }
        )
    return pd.DataFrame(
        rows, columns=["relative_path", "subject", "session", "task", "run", "suffix", "kind"]
    )


def write_inventory_outputs(inventory: dict[str, Any], output_dir: Path) -> None:
    """Write CSV, Markdown, and provenance outputs for one dataset inventory."""

    accession = inventory["accession"]
    tables_root = resolve_project_path("results/tables")
    reports_root = resolve_project_path("results/reports")
    logs_root = resolve_project_path("results/logs")
    tables_root.mkdir(parents=True, exist_ok=True)
    reports_root.mkdir(parents=True, exist_ok=True)
    logs_root.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    outputs = {
        "file_manifest": tables_root / f"{accession}_file_manifest.csv",
        "subjects_summary": tables_root / f"{accession}_subjects_summary.csv",
        "eeg_sidecars": tables_root / f"{accession}_eeg_sidecars.csv",
        "channels_summary": tables_root / f"{accession}_channels_summary.csv",
        "events_summary": tables_root / f"{accession}_events_summary.csv",
        "tasks_runs_summary": tables_root / f"{accession}_tasks_runs_summary.csv",
    }
    for key, path in outputs.items():
        inventory[key].to_csv(path, index=False)

    description = read_dataset_description(Path(inventory["dataset_root"]))
    manifest = inventory["file_manifest"]
    subjects = inventory["subjects_summary"]
    sidecars = inventory["eeg_sidecars"]
    channels = inventory["channels_summary"]
    events = inventory["events_summary"]
    tasks = inventory["tasks_runs_summary"]
    raw_like_count = int((manifest["kind"] == "raw_eeg").sum()) if "kind" in manifest else 0
    participant_columns = subjects["columns"].iloc[0] if not subjects.empty else ""
    task_labels = (
        ", ".join(sorted(tasks["task"].dropna().astype(str).unique()))
        if "task" in tasks
        else ""
    )
    session_labels = (
        ", ".join(sorted(tasks["session"].dropna().astype(str).unique()))
        if "session" in tasks
        else ""
    )
    run_labels = (
        ", ".join(sorted(tasks["run"].dropna().astype(str).unique())) if "run" in tasks else ""
    )
    sampling_values = (
        ", ".join(sorted(sidecars["sampling_frequency"].dropna().astype(str).unique()))
        if "sampling_frequency" in sidecars
        else ""
    )
    reference_values = (
        ", ".join(sorted(sidecars["eeg_reference"].dropna().astype(str).unique()))
        if "eeg_reference" in sidecars
        else ""
    )
    channel_counts = (
        ", ".join(str(value) for value in sorted(channels["n_channels"].dropna().unique()))
        if "n_channels" in channels
        else ""
    )
    event_columns = (
        "; ".join(sorted(events["columns"].dropna().astype(str).unique()))
        if "columns" in events
        else ""
    )
    event_labels = (
        "; ".join(sorted(_split_values(events["trial_type_values"])))
        if "trial_type_values" in events
        else ""
    )
    event_types = (
        "; ".join(sorted(_split_values(events["type_values"]))) if "type_values" in events else ""
    )
    event_values = (
        "; ".join(sorted(_split_values(events["value_values"])))
        if "value_values" in events
        else ""
    )

    report_path = reports_root / f"{accession}_bids_inventory.md"
    lines = [
        f"# {accession} BIDS Inventory",
        "",
        "This report is generated from local metadata files only. It does not load raw EEG data.",
        "",
        f"- Dataset root: `{inventory['dataset_root']}`",
        f"- Dataset title: {description.get('Name', 'not available')}",
        f"- BIDS version: {description.get('BIDSVersion', 'not available')}",
        f"- License: {description.get('License', 'not available')}",
        f"- Dataset DOI: {description.get('DatasetDOI', 'not available')}",
        f"- Authors: {', '.join(str(author) for author in description.get('Authors', []))}",
        f"- File manifest rows: {len(inventory['file_manifest'])}",
        f"- Raw-like files present: {raw_like_count}",
        f"- Participant columns: {participant_columns}",
        f"- Sampling frequencies: {sampling_values}",
        f"- EEG references: {reference_values}",
        f"- Channel summary rows: {len(inventory['channels_summary'])}",
        f"- Channel count values: {channel_counts}",
        f"- Event summary rows: {len(inventory['events_summary'])}",
        f"- Event columns: {event_columns}",
        f"- Event labels: {event_labels}",
        f"- Event type values: {event_types}",
        f"- Event value codes: {event_values}",
        f"- Task labels: {task_labels}",
        f"- Sessions: {session_labels}",
        f"- Runs: {run_labels}",
        "",
    ]
    ensure_parent(report_path).write_text("\n".join(lines), encoding="utf-8")
    write_markdown_table(
        inventory["subjects_summary"], report_path, title="Participants Summary", append=True
    )
    write_markdown_table(
        inventory["tasks_runs_summary"].head(25),
        report_path,
        title="Task/Run Summary Preview",
        append=True,
    )
    write_markdown_table(
        inventory["eeg_sidecars"].head(25),
        report_path,
        title="EEG Sidecar Preview",
        append=True,
    )
    write_markdown_table(
        inventory["channels_summary"].head(25),
        report_path,
        title="Channel File Preview",
        append=True,
    )
    write_markdown_table(
        inventory["events_summary"].head(25),
        report_path,
        title="Event File Preview",
        append=True,
    )

    provenance = make_provenance_record(
        "scripts/02_bids_inventory.py",
        ["config/datasets.yaml"],
        {"dataset_accession": accession, "dataset_root": str(inventory["dataset_root"])},
    )
    write_provenance_json(provenance, logs_root / f"{accession}_inventory_provenance.json")


def _entity(filename: str, entity: str) -> str | None:
    match = re.search(rf"(?:^|_){entity}-([^_]+)", filename)
    return match.group(1) if match else None


def _unique_join(frame: pd.DataFrame, column: str) -> str:
    if column not in frame.columns:
        return ""
    values = sorted(str(value) for value in frame[column].dropna().unique())
    return ",".join(values)


def _split_values(series: pd.Series) -> set[str]:
    values: set[str] = set()
    for value in series.dropna().astype(str):
        for part in value.replace(",", ";").split(";"):
            clean = part.strip()
            if clean:
                values.add(clean)
    return values


def build_inventory(root: str | Path, *, accession: str, **_: Any) -> list[dict[str, Any]]:
    """Compatibility wrapper returning manifest records."""

    frame = list_bids_files(Path(root))
    frame.insert(0, "accession", accession)
    return frame.to_dict(orient="records")


def inventory_to_frame(records: list[dict[str, Any]]) -> pd.DataFrame:
    """Compatibility wrapper converting manifest records to a DataFrame."""

    return pd.DataFrame(records)
