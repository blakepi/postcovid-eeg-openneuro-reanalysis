# Phase 4B ds007823 Modeling-Unlock Completion Report

No inference was run, and no p-values, group effect sizes, classifiers, or scientific EEG claims were produced.

## Lock validation
| dataset | phase | semantic_lock_hash | status | group_mapping_approved | condition_mapping_approved | recovery_approved | full_raw_download_permission | full_preprocessing_permission | full_feature_extraction_permission | inferential_statistics_permission | ds007605_permission | cross_dataset_permission | phase4b_status | warnings |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ds007823 | 4B | 3e4de9849490d17a | human_approved | True | True | False | True | True | True | False | False | False | pending_human_modeling_approval |  |
## Candidate analysis set summary
- eyes_closed rows: 15984; subjects: 148
- eyes_open rows: 4968; subjects: 46
- deferred/excluded subject-condition rows: 144
- aperiodic proxy rows deferred: 1358
## Feature readiness status counts
`{'phase5_secondary_candidate': 200, 'phase5_primary_candidate': 16}`
## Design audit
| condition | model_tier | formula_template | predictors_requested | predictors_used | n_rows | n_columns | rank | full_rank | outcome_included | models_fit | p_values_computed | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eyes_closed | model_0_descriptive_design_only | {feature} ~ group_harmonized | group_harmonized | group_harmonized | 148 | 2 | 2 | True | False | False | False | predictor-only design matrix audit; no outcome model fit |
| eyes_closed | model_1_sex_adjusted | {feature} ~ group_harmonized + sex | group_harmonized;sex | group_harmonized;sex | 148 | 3 | 3 | True | False | False | False | predictor-only design matrix audit; no outcome model fit |
| eyes_closed | model_2_qc_sensitivity | {feature} ~ group_harmonized + sex + effective_clean_data_seconds + rejected_epoch_fraction + bad_channel_fraction | group_harmonized;sex;effective_clean_data_seconds;rejected_epoch_fraction;bad_channel_fraction;n_eeg_channels | group_harmonized;sex;effective_clean_data_seconds;rejected_epoch_fraction;bad_channel_fraction;n_eeg_channels | 148 | 7 | 6 | False | False | False | False | predictor-only design matrix audit; no outcome model fit |
| eyes_open | model_0_descriptive_design_only | {feature} ~ group_harmonized | group_harmonized | group_harmonized | 46 | 2 | 2 | True | False | False | False | predictor-only design matrix audit; no outcome model fit |
| eyes_open | model_1_sex_adjusted | {feature} ~ group_harmonized + sex | group_harmonized;sex | group_harmonized;sex | 46 | 3 | 3 | True | False | False | False | predictor-only design matrix audit; no outcome model fit |
| eyes_open | model_2_qc_sensitivity | {feature} ~ group_harmonized + sex + effective_clean_data_seconds + rejected_epoch_fraction + bad_channel_fraction | group_harmonized;sex;effective_clean_data_seconds;rejected_epoch_fraction;bad_channel_fraction;n_eeg_channels | group_harmonized;sex;effective_clean_data_seconds;rejected_epoch_fraction;bad_channel_fraction;n_eeg_channels | 46 | 7 | 6 | False | False | False | False | predictor-only design matrix audit; no outcome model fit |
## Human decisions required
- [ ] Approve eyes-closed as primary condition.
- [ ] Decide whether eyes-open is secondary, exploratory, or QC-only.
- [ ] Confirm recovery remains excluded.
- [ ] Approve primary feature families.
- [ ] Approve exclusion of aperiodic proxy outputs.
- [ ] Decide whether to run Phase 4C true specparam extraction before Phase 5.
- [ ] Approve model tiers.
- [ ] Approve covariates.
- [ ] Approve multiple-testing correction scope.
- [ ] Approve excluded-row policy.
- [ ] Explicitly authorize Phase 5 inference by editing modeling lock.
