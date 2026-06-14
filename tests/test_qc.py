import pandas as pd

from postcovid_eeg.qc import apply_planned_qc_thresholds, required_qc_columns, validate_qc_table


def test_required_qc_columns_include_clean_data() -> None:
    assert "clean_data_seconds" in required_qc_columns()


def test_validate_qc_table_reports_missing_columns() -> None:
    audit = validate_qc_table(pd.DataFrame({"dataset": ["ds007823"]}))

    assert not audit.loc[audit["column"] == "clean_data_seconds", "present"].iloc[0]


def test_apply_planned_qc_thresholds_flags_rows() -> None:
    df = pd.DataFrame(
        {
            "clean_data_seconds": [130, 30],
            "bad_channel_fraction": [0.1, 0.4],
            "rejected_epoch_fraction": [0.2, 0.6],
        }
    )

    output = apply_planned_qc_thresholds(
        df,
        {
            "min_clean_data_sec_primary": 120,
            "max_bad_channel_fraction": 0.30,
            "max_rejected_epoch_fraction": 0.50,
        },
    )

    assert output["qc_pass_primary"].tolist() == [True, False]
