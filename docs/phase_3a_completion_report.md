# Phase 3A Completion Report

Phase 3A completed as a ds007823-only expanded raw-data pilot. No inferential statistics or scientific EEG claims were produced.

## Selection

| dataset | subject_id | group_original | sex | selection_stratum | selected | selection_reason | phase2_pilot_subject | metadata_available | events_available | channels_available | raw_already_available | raw_download_status | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ds007823 | sub-CUCOV003 | Control | F | Control|F | True | Expanded pilot balance by group_original and sex; group labels are sampling strata only. | True | True | True | True | True | already_available | No clinical meaning is assigned to group_original in Phase 3A. |
| ds007823 | sub-CUCOV051 | Control | F | Control|F | True | Expanded pilot balance by group_original and sex; group labels are sampling strata only. | True | True | True | True | True | already_available | No clinical meaning is assigned to group_original in Phase 3A. |
| ds007823 | sub-CUCOV057 | Control | F | Control|F | True | Expanded pilot balance by group_original and sex; group labels are sampling strata only. | False | True | True | True | False | planned | No clinical meaning is assigned to group_original in Phase 3A. |
| ds007823 | sub-CUCOV060 | Control | F | Control|F | True | Expanded pilot balance by group_original and sex; group labels are sampling strata only. | False | True | True | True | False | planned | No clinical meaning is assigned to group_original in Phase 3A. |
| ds007823 | sub-CUCOV063 | Control | F | Control|F | True | Expanded pilot balance by group_original and sex; group labels are sampling strata only. | False | True | True | True | False | planned | No clinical meaning is assigned to group_original in Phase 3A. |
| ds007823 | sub-CUCOV068 | Control | F | Control|F | True | Expanded pilot balance by group_original and sex; group labels are sampling strata only. | False | True | True | True | False | planned | No clinical meaning is assigned to group_original in Phase 3A. |
| ds007823 | sub-CUCOV072 | Control | F | Control|F | True | Expanded pilot balance by group_original and sex; group labels are sampling strata only. | False | True | True | True | False | planned | No clinical meaning is assigned to group_original in Phase 3A. |
| ds007823 | sub-CUCOV074 | Control | F | Control|F | True | Expanded pilot balance by group_original and sex; group labels are sampling strata only. | False | True | True | True | False | planned | No clinical meaning is assigned to group_original in Phase 3A. |
| ds007823 | sub-CUCOV055 | Control | M | Control|M | True | Expanded pilot balance by group_original and sex; group labels are sampling strata only. | False | True | True | True | False | planned | No clinical meaning is assigned to group_original in Phase 3A. |
| ds007823 | sub-CUCOV056 | Control | M | Control|M | True | Expanded pilot balance by group_original and sex; group labels are sampling strata only. | False | True | True | True | False | planned | No clinical meaning is assigned to group_original in Phase 3A. |
| ds007823 | sub-CUCOV075 | Control | M | Control|M | True | Expanded pilot balance by group_original and sex; group labels are sampling strata only. | False | True | True | True | False | planned | No clinical meaning is assigned to group_original in Phase 3A. |
| ds007823 | sub-CUCOV092 | Control | M | Control|M | True | Expanded pilot balance by group_original and sex; group labels are sampling strata only. | False | True | True | True | False | planned | No clinical meaning is assigned to group_original in Phase 3A. |

## Raw download

- Manifest rows: 229
- Raw-like rows: 32
- Selected-file size GB: 0.207
- Git ignored summary: `!! data/raw_pilot/`

## Raw reading and conditions

- Loaded files: 32

| condition | support_status | n |
| --- | --- | --- |
| eyes_closed | partly_supported | 4 |
| eyes_closed | supported | 28 |
| eyes_open | partly_supported | 2 |
| eyes_open | supported | 30 |
| recovery | human_review_required | 10 |
| recovery | partly_supported | 3 |
| recovery | unsupported | 19 |

## QC and threshold sensitivity

- Passing QC rows at primary threshold: 53

| amplitude_rejection_uv | condition | n_subjects | median_clean_seconds | min_clean_seconds | median_rejected_fraction | pass_count |
| --- | --- | --- | --- | --- | --- | --- |
| 100.0 | eyes_closed | 32 | 910.86 | 0.0 | 0.0970009372071227 | 26 |
| 100.0 | eyes_open | 32 | 59.925 | 0.0 | 0.4702380952380952 | 13 |
| 150.0 | eyes_closed | 32 | 1068.6625 | 0.0 | 0.0336248629886737 | 29 |
| 150.0 | eyes_open | 32 | 77.9025 | 0.0 | 0.187683284457478 | 24 |
| 200.0 | eyes_closed | 32 | 1084.6425 | 0.0 | 0.0159383620762604 | 29 |
| 200.0 | eyes_open | 32 | 95.88 | 0.0 | 0.069047619047619 | 30 |
| 300.0 | eyes_closed | 32 | 1086.64 | 0.0 | 0.0 | 29 |
| 300.0 | eyes_open | 32 | 103.87 | 0.0 | 0.0 | 30 |

## Feature readiness

- Computed feature rows: 6900

| condition | region | feature_name | rows | computed_rows | missing_rows |
| --- | --- | --- | --- | --- | --- |
| eyes_closed | all_eeg | aperiodic_exponent_proxy | 30 | 30 | 0 |
| eyes_closed | all_eeg | epochs_available | 2 | 0 | 2 |
| eyes_closed | all_eeg | individual_alpha_frequency | 30 | 30 | 0 |
| eyes_closed | all_eeg | log_alpha_power | 30 | 30 | 0 |
| eyes_closed | all_eeg | log_beta_power | 30 | 30 | 0 |
| eyes_closed | all_eeg | log_delta_power | 30 | 30 | 0 |
| eyes_closed | all_eeg | log_high_beta_power | 30 | 30 | 0 |
| eyes_closed | all_eeg | log_low_beta_power | 30 | 30 | 0 |
| eyes_closed | all_eeg | log_theta_power | 30 | 30 | 0 |
| eyes_closed | all_eeg | relative_alpha_power | 30 | 30 | 0 |
| eyes_closed | all_eeg | relative_beta_power | 30 | 30 | 0 |
| eyes_closed | all_eeg | relative_delta_power | 30 | 30 | 0 |
| eyes_closed | all_eeg | relative_high_beta_power | 30 | 30 | 0 |
| eyes_closed | all_eeg | relative_low_beta_power | 30 | 30 | 0 |
| eyes_closed | all_eeg | relative_theta_power | 30 | 30 | 0 |
| eyes_closed | all_eeg | slowing_index | 30 | 30 | 0 |
| eyes_closed | all_eeg | theta_alpha_ratio | 30 | 30 | 0 |
| eyes_closed | all_eeg | theta_beta_ratio | 30 | 30 | 0 |
| eyes_closed | central | aperiodic_exponent_proxy | 30 | 30 | 0 |
| eyes_closed | central | log_alpha_power | 30 | 30 | 0 |

## QC bias audit

| audit_dimension | audit_value | rows | subjects | pass_rows | median_clean_seconds | median_rejected_fraction |
| --- | --- | --- | --- | --- | --- | --- |
| group_original | Control | 32 | 16 | 29 | 127.84 | 0.040404040404040345 |
| group_original | Covid | 32 | 16 | 24 | 119.85 | 0.09526209677419355 |
| sex | F | 32 | 16 | 28 | 127.84 | 0.08973214285714284 |
| sex | M | 32 | 16 | 25 | 107.86500000000001 | 0.049007936507936445 |
| condition | eyes_closed | 32 | 32 | 29 | 1068.6625 | 0.033624862988673704 |
| condition | eyes_open | 32 | 32 | 24 | 77.9025 | 0.187683284457478 |

## Recommendation

Proceed to Phase 3B after human review of group and condition semantics. Use ds007823 only; keep ds007605 and cross-dataset convergence deferred.
