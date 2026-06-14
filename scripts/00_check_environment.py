"""Check Phase 0 configuration and local runtime."""

from __future__ import annotations

import importlib
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import (  # noqa: E402
    dataset_configs,
    ensure_directories,
    load_project_config,
)
from postcovid_eeg.openneuro_access import check_openneuro_tooling  # noqa: E402
from postcovid_eeg.preprocessing_plan import (  # noqa: E402
    assert_phase0_preprocessing_boundary,
)
from postcovid_eeg.provenance import (  # noqa: E402
    make_provenance_record,
    write_provenance_json,
)
from postcovid_eeg.reporting import render_status_badge  # noqa: E402
from postcovid_eeg.stats_plan import validate_stats_plan  # noqa: E402

CORE_IMPORTS = {
    "numpy": "numpy",
    "pandas": "pandas",
    "scipy": "scipy",
    "statsmodels": "statsmodels",
    "matplotlib": "matplotlib",
    "pyyaml": "yaml",
    "tqdm": "tqdm",
    "joblib": "joblib",
    "mne": "mne",
    "mne-bids": "mne_bids",
    "pybids": "bids",
    "openneuro-py": "openneuro",
}

OPTIONAL_IMPORTS = {
    "fooof": "fooof",
    "specparam": "specparam",
    "autoreject": "autoreject",
    "mne-icalabel": "mne_icalabel",
    "mne-connectivity": "mne_connectivity",
    "pycrostates": "pycrostates",
}


def _check_imports(imports: dict[str, str]) -> dict[str, bool]:
    result = {}
    for label, module in imports.items():
        try:
            importlib.import_module(module)
        except Exception:
            result[label] = False
        else:
            result[label] = True
    return result


def _status_table(title: str, statuses: dict[str, bool]) -> list[str]:
    lines = [f"## {title}", "", "| Item | Status |", "| --- | --- |"]
    for item, ok in sorted(statuses.items()):
        lines.append(f"| {item} | {render_status_badge('ok' if ok else 'missing')} |")
    lines.append("")
    return lines


def main() -> int:
    configs = load_project_config(ROOT / "config")
    datasets = dataset_configs(configs["datasets"])
    assert_phase0_preprocessing_boundary(configs["preprocessing"])
    validate_stats_plan(configs["stats"])
    ensure_directories(configs["paths"])

    core = _check_imports(CORE_IMPORTS)
    optional = _check_imports(OPTIONAL_IMPORTS)
    tooling = check_openneuro_tooling()
    git_available = shutil.which("git") is not None

    report_path = ROOT / "results" / "reports" / "environment_check.md"
    provenance = make_provenance_record(
        "scripts/00_check_environment.py",
        [
            "config/datasets.yaml",
            "config/paths.yaml",
            "config/preprocessing.yaml",
            "config/stats.yaml",
        ],
        {
            "datasets": sorted(datasets),
            "core_imports": core,
            "optional_imports": optional,
            "openneuro_tooling": tooling,
            "git_available": git_available,
        },
    )
    lines = [
        "# Environment Check",
        "",
        f"- Python: {sys.version.split()[0]}",
        f"- Working directory: {Path.cwd()}",
        f"- Project root: {ROOT}",
        f"- Git available: {git_available}",
        f"- OpenNeuro tooling: {tooling}",
        "",
    ]
    lines.extend(_status_table("Core Dependencies", core))
    lines.extend(_status_table("Optional/Future Dependencies", optional))
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")
    write_provenance_json(
        provenance, ROOT / "results" / "logs" / "environment_check_provenance.json"
    )

    print("\n".join(lines))
    missing_core = [name for name, ok in core.items() if not ok]
    if missing_core:
        print(f"Missing core dependencies: {', '.join(missing_core)}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
