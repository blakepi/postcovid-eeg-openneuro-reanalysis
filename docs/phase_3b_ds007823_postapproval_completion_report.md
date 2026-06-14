# Phase 3B ds007823 Post-Approval Completion Report

This report is technical only. No inferential statistics, group effects, or scientific EEG claims were produced.

## Semantic lock

- Status: `human_approved`
- Hash: `3e4de9849490d17a`
- Approved by: `GBP/human reviewer`
- Approval date: `2026-06-13`
- Recovery remains deferred.
- ds007605 processing remains disallowed.
- Inferential statistics remain disallowed.

## Environment and commands

- Python executable: `C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe`
- Python version: `3.11.15`
- Platform: `Windows-10-10.0.26200-SP0`
- Tests/lint status should be taken from the final command outputs in the Codex response.

## Full raw download

- Manifest rows: 1190
- Raw-like files: 169
- Primary raw files: 169
- Total manifest size GB: 1.075
- ds007605 manifest/path rows: 0
- Raw git ignored status: `?? data/interim/
?? data/processed/
?? data/raw/
!! data/raw/ds007823/`

## Raw reading summary

- Loaded: 169
- Failed: 0
- Sampling rates: [200.0]
- EEG channel counts: [21, 22]
- Duration range sec: 282.0 to 1200.0

## Condition support

| condition | condition_support_status | n |
| --- | --- | --- |
| eyes_closed | insufficient_condition_duration | 10 |
| eyes_closed | missing_approved_label | 1 |
| eyes_closed | supported | 158 |
| eyes_open | insufficient_condition_duration | 10 |
| eyes_open | missing_approved_label | 2 |
| eyes_open | supported | 157 |
| recovery | unsupported | 169 |

Recovery was not extracted and remains deferred.

## Preprocessing QC

| condition | qc_status | n |
| --- | --- | --- |
| eyes_closed | insufficient_condition_duration | 10 |
| eyes_closed | missing_approved_label | 1 |
| eyes_closed | pass | 148 |
| eyes_closed | preprocessing_failed | 1 |
| eyes_closed | too_many_bad_channels | 1 |
| eyes_closed | too_many_rejected_epochs | 8 |
| eyes_open | insufficient_clean_data | 78 |
| eyes_open | insufficient_condition_duration | 10 |
| eyes_open | missing_approved_label | 2 |
| eyes_open | pass | 46 |
| eyes_open | preprocessing_failed | 1 |
| eyes_open | too_many_bad_channels | 1 |
| eyes_open | too_many_rejected_epochs | 31 |

- Effective clean seconds range: 0.0 to 730.0
- Rejected epoch fraction range: 0.0 to 1.0
- Clean-time invariants passed: `True`

## Feature extraction

- Feature rows: 22310
- Feature families: ['absolute_log_bandpower', 'aperiodic_proxy', 'individual_alpha_frequency', 'relative_bandpower', 'spectral_ratio']
- Regions: ['central', 'frontal', 'global', 'occipital', 'parietal', 'posterior', 'temporal']
- Aperiodic values are marked as readiness/proxy outputs unless separately approved later.

## Feature missingness

| feature_family | feature_name | rows | missing_rows |
| --- | --- | --- | --- |
| absolute_log_bandpower | log_alpha_power | 1358 | 0 |
| absolute_log_bandpower | log_beta_power | 1358 | 0 |
| absolute_log_bandpower | log_delta_power | 1358 | 0 |
| absolute_log_bandpower | log_high_beta_power | 1358 | 0 |
| absolute_log_bandpower | log_low_beta_power | 1358 | 0 |
| absolute_log_bandpower | log_theta_power | 1358 | 0 |
| aperiodic_proxy | aperiodic_exponent_proxy | 1358 | 0 |
| individual_alpha_frequency | individual_alpha_frequency | 582 | 0 |
| relative_bandpower | relative_alpha_power | 1358 | 0 |
| relative_bandpower | relative_beta_power | 1358 | 0 |
| relative_bandpower | relative_delta_power | 1358 | 0 |
| relative_bandpower | relative_high_beta_power | 1358 | 0 |
| relative_bandpower | relative_low_beta_power | 1358 | 0 |
| relative_bandpower | relative_theta_power | 1358 | 0 |
| spectral_ratio | slowing_index | 1358 | 0 |
| spectral_ratio | theta_alpha_ratio | 1358 | 0 |
| spectral_ratio | theta_beta_ratio | 1358 | 0 |

## Technical attrition by group and sex

All group/sex summaries are technical QC attrition summaries only; not biological or clinical comparisons.

| group_original | qc_status | rows | subjects | median_effective_clean_seconds | median_rejected_epoch_fraction | notes |
| --- | --- | --- | --- | --- | --- | --- |
| Control | insufficient_clean_data | 39 | 39 | 50.0 | 0.28 | Technical QC attrition only; not a biological or clinical comparison. |
| Control | insufficient_condition_duration | 12 | 12 | 0.0 | 1.0 | Technical QC attrition only; not a biological or clinical comparison. |
| Control | missing_approved_label | 2 | 1 | 0.0 | 1.0 | Technical QC attrition only; not a biological or clinical comparison. |
| Control | pass | 96 | 74 | 253.0 | 0.0387091943695716 | Technical QC attrition only; not a biological or clinical comparison. |
| Control | preprocessing_failed | 2 | 1 | 0.0 | 1.0 | Technical QC attrition only; not a biological or clinical comparison. |
| Control | too_many_rejected_epochs | 15 | 11 | 0.0 | 1.0 | Technical QC attrition only; not a biological or clinical comparison. |
| Covid | insufficient_clean_data | 39 | 39 | 50.0 | 0.2666666666666666 | Technical QC attrition only; not a biological or clinical comparison. |
| Covid | insufficient_condition_duration | 8 | 8 | 0.0 | 1.0 | Technical QC attrition only; not a biological or clinical comparison. |
| Covid | missing_approved_label | 1 | 1 | 0.0 | 1.0 | Technical QC attrition only; not a biological or clinical comparison. |
| Covid | pass | 98 | 78 | 206.00000000000009 | 0.0597147950089126 | Technical QC attrition only; not a biological or clinical comparison. |
| Covid | too_many_bad_channels | 2 | 1 | 80.0 | 0.276774193548387 | Technical QC attrition only; not a biological or clinical comparison. |
| Covid | too_many_rejected_epochs | 24 | 20 | 23.99999999999997 | 0.7453703703703703 | Technical QC attrition only; not a biological or clinical comparison. |

| sex | qc_status | rows | subjects | median_effective_clean_seconds | median_rejected_epoch_fraction | notes |
| --- | --- | --- | --- | --- | --- | --- |
| F | insufficient_clean_data | 50 | 50 | 50.0 | 0.2834821428571428 | Technical QC attrition only; not a biological or clinical comparison. |
| F | insufficient_condition_duration | 13 | 13 | 0.0 | 1.0 | Technical QC attrition only; not a biological or clinical comparison. |
| F | pass | 112 | 91 | 220.0 | 0.0557715485401033 | Technical QC attrition only; not a biological or clinical comparison. |
| F | preprocessing_failed | 2 | 1 | 0.0 | 1.0 | Technical QC attrition only; not a biological or clinical comparison. |
| F | too_many_bad_channels | 2 | 1 | 80.0 | 0.276774193548387 | Technical QC attrition only; not a biological or clinical comparison. |
| F | too_many_rejected_epochs | 29 | 23 | 16.0 | 0.8095238095238095 | Technical QC attrition only; not a biological or clinical comparison. |
| M | insufficient_clean_data | 28 | 28 | 50.0 | 0.2357142857142856 | Technical QC attrition only; not a biological or clinical comparison. |
| M | insufficient_condition_duration | 7 | 7 | 0.0 | 1.0 | Technical QC attrition only; not a biological or clinical comparison. |
| M | missing_approved_label | 3 | 2 | 0.0 | 1.0 | Technical QC attrition only; not a biological or clinical comparison. |
| M | pass | 82 | 61 | 240.0 | 0.0385185185185185 | Technical QC attrition only; not a biological or clinical comparison. |
| M | too_many_rejected_epochs | 10 | 8 | 16.0 | 0.8541666666666667 | Technical QC attrition only; not a biological or clinical comparison. |

## Phase 4 readiness

Recommendation: Phase 4A full-cohort ds007823 QC and feature-readiness review only. Do not start inferential modeling without a separate human approval.

| component | phase4_status | evidence | blockers | recommended_phase4_action | notes |
| --- | --- | --- | --- | --- | --- |
| semantic lock | ready_for_qc_review | human_approved lock validated | statistical modeling still requires future human approval | Phase 4A: full-cohort ds007823 QC and feature-readiness review only | No inferential statistics in Phase 3B. |
| full preprocessing QC | needs_qc_review | qc_rows=338; pass_rows=194 | review attrition before modeling | Review QC attrition and clean-time distributions. | Technical QC attrition only; not a biological or clinical comparison. |
| feature table | needs_qc_review | feature_rows=22310 | feature missingness/readiness review required | Freeze feature table only after QC review. | No group effects were computed. |
