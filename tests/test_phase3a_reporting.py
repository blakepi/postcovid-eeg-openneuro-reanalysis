import pandas as pd


def test_phase3a_reporting_placeholder_table_shape() -> None:
    frame = pd.DataFrame({"component": ["raw reading"], "phase3b_status": ["ready_for_phase3b"]})

    assert frame.shape == (1, 2)
