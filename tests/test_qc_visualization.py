# ruff: noqa: E501

import pandas as pd

from postcovid_eeg.qc_visualization import plot_count_bar, plot_histogram


def test_qc_visualization_writes_histogram(tmp_path) -> None:
    output = plot_histogram(
        pd.DataFrame({"effective_clean_data_seconds": [0, 60, 120]}),
        "effective_clean_data_seconds",
        tmp_path / "hist.png",
        title="Effective clean seconds",
    )

    assert output.exists()


def test_qc_visualization_writes_count_bar(tmp_path) -> None:
    output = plot_count_bar(
        pd.DataFrame({"readiness_status": ["ready", "not_ready", "ready"]}),
        "readiness_status",
        tmp_path / "bar.png",
        title="Readiness counts",
    )

    assert output.exists()

