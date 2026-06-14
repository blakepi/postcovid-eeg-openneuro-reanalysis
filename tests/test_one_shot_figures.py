# ruff: noqa: E501

import pandas as pd

from postcovid_eeg.one_shot_figures import make_manuscript_figures


def test_one_shot_figures_generate_files(tmp_path) -> None:
    summary = pd.DataFrame({"condition": ["eyes_closed"], "feature_family": ["f"], "nominal_p_lt_0_05": [0], "fdr_q_lt_0_05": [0]})
    qc = pd.DataFrame({"condition": ["eyes_closed"], "qc_status": ["pass"]})
    fdr = pd.DataFrame({"condition": ["eyes_closed"], "model_tier": ["group_plus_sex_primary"], "feature_name": ["x"], "region": ["r"], "coef": [0.0], "ci_low": [-1.0], "ci_high": [1.0], "q_value": [1.0], "p_value": [0.5]})
    diagnostics = pd.DataFrame({"condition_number": [1.0], "max_abs_standardized_residual": [0.5], "max_cooks_distance": [0.1]})

    paths = make_manuscript_figures(summary, qc, fdr, diagnostics, tmp_path)

    assert len(paths) == 5
