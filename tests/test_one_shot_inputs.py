# ruff: noqa: E501

from postcovid_eeg.one_shot_inputs import audit_inputs


def test_one_shot_input_audit_catches_missing_file() -> None:
    audit = audit_inputs(["definitely_missing_one_shot_file.csv"])

    assert audit.loc[0, "status"] == "fail"
