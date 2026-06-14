import json
from pathlib import Path

from postcovid_eeg.provenance import make_provenance_record, write_provenance_json


def test_make_provenance_record_contains_required_fields() -> None:
    provenance = make_provenance_record(
        "unit-test", ["config/datasets.yaml"], {"dataset": "ds007823"}
    )

    assert provenance["script_name"] == "unit-test"
    assert "timestamp_utc" in provenance
    assert "python_version" in provenance
    assert "package_versions" in provenance
    assert provenance["extra"]["dataset"] == "ds007823"


def test_write_provenance_json_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "prov.json"
    provenance = make_provenance_record("unit-test", [])

    write_provenance_json(provenance, path)

    loaded = json.loads(path.read_text(encoding="utf-8"))
    assert loaded["script_name"] == "unit-test"
