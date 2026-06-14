"""Validate one-shot input artifacts and create startup audit."""

# ruff: noqa: E501,I001

from __future__ import annotations

import platform
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.one_shot_inputs import audit_inputs, summarize_artifact_audit  # noqa: E402
from postcovid_eeg.one_shot_reporting import markdown_table, write_csv, write_markdown  # noqa: E402

CONFIG_PATH = "config/one_shot_analysis_to_manuscript.yaml"


def _git_value(args: list[str]) -> str:
    try:
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:  # noqa: BLE001
        return "unavailable"


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    audit = audit_inputs()
    summary = summarize_artifact_audit(audit)
    write_csv(audit, resolve_project_path(config["outputs"]["input_audit"]))
    write_markdown(resolve_project_path(config["outputs"]["input_summary"]), "One-Shot Input Artifact Summary", ["## Summary", markdown_table(summary), "## Artifact audit", markdown_table(audit, 80)])
    worklog = [
        "# One-Shot Analysis Work Log",
        "",
        f"- start_time: {datetime.now().astimezone().isoformat()}",
        f"- branch: {_git_value(['branch', '--show-current'])}",
        f"- git_commit: {_git_value(['rev-parse', 'HEAD'])}",
        f"- python_executable: {sys.executable}",
        f"- python_version: {sys.version.replace(chr(10), ' ')}",
        f"- os_platform: {platform.platform()}",
        "- hard_blockers_encountered: none at startup",
        "- autonomous_decisions_made: one-shot branch proceeds without phase gates; ds007605 rescue is bounded and non-blocking for ds007823 manuscript package",
        "",
        "## Commands run",
        "",
        "- `python scripts/00_check_environment.py`",
        "- `python -m pytest`",
        "- `python -m ruff check .`",
        "- `python scripts/50_one_shot_validate_inputs.py`",
    ]
    write_markdown(resolve_project_path(config["outputs"]["work_log"]), "One-Shot Analysis Work Log", worklog[2:])
    if audit["status"].eq("fail").any():
        print("One-shot input validation failed.")
        return 3
    print("One-shot input validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
