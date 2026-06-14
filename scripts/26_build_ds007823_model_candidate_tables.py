"""Build frozen ds007823 Phase 4B model-candidate tables."""

# ruff: noqa: E501,I001,F401

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.analysis_set import build_phase4b_analysis_sets, write_analysis_set_manifest  # noqa: E402
from postcovid_eeg.config import load_yaml, resolve_project_path  # noqa: E402
from postcovid_eeg.ds007823_semantics import load_ds007823_semantic_lock, semantic_lock_hash  # noqa: E402
from postcovid_eeg.modeling_lock import compute_file_hash, load_modeling_lock  # noqa: E402
from postcovid_eeg.provenance import make_provenance_record, write_provenance_json  # noqa: E402

CONFIG_PATH = "config/ds007823_statistical_analysis_plan.yaml"


def main() -> int:
    config = load_yaml(resolve_project_path(CONFIG_PATH))
    semantic = load_ds007823_semantic_lock(config["inputs"]["semantic_lock"])
    modeling_lock = load_modeling_lock(config["inputs"]["modeling_lock"])
    tables = build_phase4b_analysis_sets(
        config,
        semantic_lock_hash=semantic_lock_hash(semantic),
        modeling_lock_hash=compute_file_hash(config["inputs"]["modeling_lock"]),
    )
    paths = {
        "candidate_long": "results/tables/phase4b_ds007823_model_candidate_features_long.csv",
        "primary_eyes_closed": "results/tables/phase4b_ds007823_primary_eyes_closed_candidate_features.csv",
        "secondary_eyes_open": "results/tables/phase4b_ds007823_secondary_eyes_open_candidate_features.csv",
        "deferred_or_excluded": "results/tables/phase4b_ds007823_deferred_or_excluded_rows.csv",
        "aperiodic_proxy_deferred": "results/tables/phase4b_ds007823_aperiodic_proxy_deferred_rows.csv",
    }
    manifest = write_analysis_set_manifest(tables, paths)
    manifest_path = resolve_project_path("results/tables/phase4b_ds007823_analysis_set_manifest.csv")
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest.to_csv(manifest_path, index=False)
    provenance = make_provenance_record(
        "scripts/26_build_ds007823_model_candidate_tables.py",
        [CONFIG_PATH, config["inputs"]["modeling_lock"]],
        {
            "candidate_rows": len(tables["candidate_long"]),
            "primary_rows": len(tables["primary_eyes_closed"]),
            "secondary_rows": len(tables["secondary_eyes_open"]),
            "deferred_rows": len(tables["deferred_or_excluded"]),
            "aperiodic_proxy_rows": len(tables["aperiodic_proxy_deferred"]),
            "modeling_lock_status": modeling_lock.get("status"),
            "inference_enabled": False,
        },
    )
    write_provenance_json(provenance, resolve_project_path("results/logs/phase4b_analysis_set_provenance.json"))
    print(f"Phase 4B candidate tables frozen: candidate_rows={len(tables['candidate_long'])}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
