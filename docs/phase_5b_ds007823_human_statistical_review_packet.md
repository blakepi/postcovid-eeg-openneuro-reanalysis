# Phase 5B ds007823 Human Statistical Review Packet

Phase 5B is a statistical review and robustness audit. It does not make biomarker, diagnostic, causal, cross-dataset, recovery, classifier, or manuscript-level mechanistic claims.

## Phase 5A input validation
| check_name | status | evidence | notes |
| --- | --- | --- | --- |
| required_result_columns | pass | [] | Phase 5A result schema |
| result_rows_present | pass | 648 | Phase 5A result rows |
| diagnostic_rows_present | pass | 648 | Phase 5A diagnostic rows |
| ds007823_only | pass | ['ds007823'] | no ds007605 rows |
| approved_conditions_only | pass | ['eyes_closed', 'eyes_open'] | eyes-closed and eyes-open only |
| no_recovery_rows | pass | 0 | recovery remains deferred |
| no_aperiodic_proxy_rows | pass | 0 | aperiodic proxy outputs not modeled |
| q_value_present | pass | True | FDR column exists |
| condition_roles_preserved | pass | {'eyes_closed': 'primary', 'eyes_open': 'secondary_exploratory'} | eyes-closed primary; eyes-open secondary/exploratory |
| analysis_dataset_available | pass | 20952 | enables sensitivity reruns |
| analysis_dataset_ds007823_only | pass | ['ds007823'] | no ds007605 analysis rows |
| analysis_dataset_no_recovery | pass | 0 | no recovery sensitivity rows |
## Result counts
| metric | value |
| --- | --- |
| models_reviewed | 648 |
| fdr_q_lt_0_05 | 0 |
| nominal_p_lt_0_05 | 6 |
| eyes_closed_nominal_p_lt_0_05 | 0 |
| eyes_open_nominal_p_lt_0_05 | 6 |
## Diagnostic summary
| condition | condition_role | model_tier | models | flag_high_condition_number | flag_high_standardized_residual | flag_high_cooks_distance | flag_cooks_distance_4_over_n | flag_low_condition_n | flag_low_group_n | flag_rank_or_collinearity_warning | status_moderate_flags | status_major_flags | status_do_not_interpret_without_review | status_diagnostically_clean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eyes_closed | primary | model_1_unadjusted_group | 108 | 0 | 63 | 0 | 108 | 0 | 0 | 0 | 108 | 0.0 | 0.0 | 0.0 |
| eyes_closed | primary | model_2_sex_adjusted | 108 | 0 | 61 | 0 | 108 | 0 | 0 | 0 | 108 | 0.0 | 0.0 | 0.0 |
| eyes_closed | primary | model_3_qc_adjusted | 108 | 108 | 60 | 2 | 108 | 0 | 0 | 0 | 48 | 58.0 | 2.0 | 0.0 |
| eyes_open | secondary_exploratory | model_1_unadjusted_group | 108 | 0 | 41 | 0 | 102 | 0 | 0 | 0 | 102 | 0.0 | 0.0 | 6.0 |
| eyes_open | secondary_exploratory | model_2_sex_adjusted | 108 | 0 | 37 | 0 | 105 | 0 | 0 | 0 | 105 | 0.0 | 0.0 | 3.0 |
| eyes_open | secondary_exploratory | model_3_qc_adjusted | 108 | 108 | 39 | 28 | 107 | 0 | 0 | 0 | 54 | 41.0 | 13.0 | 0.0 |
## Family/tier summary
| condition | condition_role | feature_family | model_tier | models | completed | nominal_p_lt_0_05 | fdr_q_lt_0_05 | median_abs_hedges_g | summary_level |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| eyes_closed | primary | absolute_log_bandpower | model_1_unadjusted_group | 42 | 42 | 0 | 0 | 0.1432524690545494 | condition_feature_family_model_tier |
| eyes_closed | primary | absolute_log_bandpower | model_2_sex_adjusted | 42 | 42 | 0 | 0 | 0.1432524690545494 | condition_feature_family_model_tier |
| eyes_closed | primary | absolute_log_bandpower | model_3_qc_adjusted | 42 | 42 | 0 | 0 | 0.1432524690545494 | condition_feature_family_model_tier |
| eyes_closed | primary | individual_alpha_frequency | model_1_unadjusted_group | 3 | 3 | 0 | 0 | 0.0374411507617519 | condition_feature_family_model_tier |
| eyes_closed | primary | individual_alpha_frequency | model_2_sex_adjusted | 3 | 3 | 0 | 0 | 0.0374411507617519 | condition_feature_family_model_tier |
| eyes_closed | primary | individual_alpha_frequency | model_3_qc_adjusted | 3 | 3 | 0 | 0 | 0.0374411507617519 | condition_feature_family_model_tier |
| eyes_closed | primary | relative_bandpower | model_1_unadjusted_group | 42 | 42 | 0 | 0 | 0.0922046599133107 | condition_feature_family_model_tier |
| eyes_closed | primary | relative_bandpower | model_2_sex_adjusted | 42 | 42 | 0 | 0 | 0.0922046599133107 | condition_feature_family_model_tier |
| eyes_closed | primary | relative_bandpower | model_3_qc_adjusted | 42 | 42 | 0 | 0 | 0.0922046599133107 | condition_feature_family_model_tier |
| eyes_closed | primary | spectral_ratio | model_1_unadjusted_group | 21 | 21 | 0 | 0 | 0.0825879183848157 | condition_feature_family_model_tier |
| eyes_closed | primary | spectral_ratio | model_2_sex_adjusted | 21 | 21 | 0 | 0 | 0.0825879183848157 | condition_feature_family_model_tier |
| eyes_closed | primary | spectral_ratio | model_3_qc_adjusted | 21 | 21 | 0 | 0 | 0.0825879183848157 | condition_feature_family_model_tier |
| eyes_open | secondary_exploratory | absolute_log_bandpower | model_1_unadjusted_group | 42 | 42 | 1 | 0 | 0.2389443333474312 | condition_feature_family_model_tier |
| eyes_open | secondary_exploratory | absolute_log_bandpower | model_2_sex_adjusted | 42 | 42 | 1 | 0 | 0.2389443333474312 | condition_feature_family_model_tier |
| eyes_open | secondary_exploratory | absolute_log_bandpower | model_3_qc_adjusted | 42 | 42 | 1 | 0 | 0.2389443333474312 | condition_feature_family_model_tier |
| eyes_open | secondary_exploratory | individual_alpha_frequency | model_1_unadjusted_group | 3 | 3 | 0 | 0 | 0.2223041361777308 | condition_feature_family_model_tier |
| eyes_open | secondary_exploratory | individual_alpha_frequency | model_2_sex_adjusted | 3 | 3 | 0 | 0 | 0.2223041361777308 | condition_feature_family_model_tier |
| eyes_open | secondary_exploratory | individual_alpha_frequency | model_3_qc_adjusted | 3 | 3 | 0 | 0 | 0.2223041361777308 | condition_feature_family_model_tier |
| eyes_open | secondary_exploratory | relative_bandpower | model_1_unadjusted_group | 42 | 42 | 1 | 0 | 0.2917878475798631 | condition_feature_family_model_tier |
| eyes_open | secondary_exploratory | relative_bandpower | model_2_sex_adjusted | 42 | 42 | 1 | 0 | 0.2917878475798631 | condition_feature_family_model_tier |
| eyes_open | secondary_exploratory | relative_bandpower | model_3_qc_adjusted | 42 | 42 | 1 | 0 | 0.2917878475798631 | condition_feature_family_model_tier |
| eyes_open | secondary_exploratory | spectral_ratio | model_1_unadjusted_group | 21 | 21 | 0 | 0 | 0.2441555981710263 | condition_feature_family_model_tier |
| eyes_open | secondary_exploratory | spectral_ratio | model_2_sex_adjusted | 21 | 21 | 0 | 0 | 0.2441555981710263 | condition_feature_family_model_tier |
| eyes_open | secondary_exploratory | spectral_ratio | model_3_qc_adjusted | 21 | 21 | 0 | 0 | 0.2441555981710263 | condition_feature_family_model_tier |
## Sensitivity feasibility
| sensitivity_check | status | required_input | notes |
| --- | --- | --- | --- |
| tier_concordance | runnable | phase5a fdr results | Uses saved Phase 5A outputs. |
| influence_exclusion_cooks_gt_4_over_n | runnable | phase5a analysis dataset | Uses model-level refits from saved analysis dataset. |
| min_effective_clean_seconds | runnable | effective_clean_data_seconds | Configured thresholds: [30, 60, 120] |
| eyes_closed_primary_summary | runnable | phase5a fdr results | Summary only, not a rerun. |
| eyes_open_exploratory_summary | runnable | phase5a fdr results | Summary only, not a rerun. |
## Sensitivity result summary
| sensitivity_check | status | rows |
| --- | --- | --- |
| influence_exclusion_cooks_gt_4_over_n | completed | 638 |
| influence_exclusion_cooks_gt_4_over_n | completed_no_high_cook_observations | 10 |
| min_effective_clean_seconds | completed | 1620 |
| qc_adjusted_vs_unadjusted | completed | 216 |
| sex_adjusted_vs_unadjusted | completed | 216 |
## Robustness classification summary
| condition | condition_role | robustness_class | models |
| --- | --- | --- | --- |
| eyes_closed | primary | no_signal_fdr_negative | 264 |
| eyes_closed | primary | unstable_due_to_diagnostics | 60 |
| eyes_open | secondary_exploratory | no_signal_fdr_negative | 264 |
| eyes_open | secondary_exploratory | nominal_only_not_fdr | 6 |
| eyes_open | secondary_exploratory | unstable_due_to_diagnostics | 54 |
## Interpretation-readiness summary
| condition | condition_role | interpretation_readiness_class | models |
| --- | --- | --- | --- |
| eyes_closed | primary | ready_for_cautious_negative_result_interpretation | 264 |
| eyes_closed | primary | requires_sensitivity_rerun | 60 |
| eyes_open | secondary_exploratory | ready_for_descriptive_only | 270 |
| eyes_open | secondary_exploratory | requires_sensitivity_rerun | 54 |
## Review conclusion
Phase 5C targeted robustness/model-review is recommended before manuscript interpretation, with special attention to diagnostic flags and influence-sensitive rows. Eyes-closed may be reviewed as FDR-negative only with diagnostic caveats.
## Guardrails
- No ds007605 processing was performed.
- No cross-dataset convergence was performed.
- No recovery analysis was performed.
- No classifiers were trained.
- No aperiodic proxy final modeling was performed.
- No biomarker, diagnostic, causal, or manuscript-level mechanistic claims are made.
## Human review questions
- Should Phase 5C rerun a reduced model plan for high-condition-number tiers?
- Are influence-sensitive rows acceptable for descriptive review only?
- Should eyes-open remain exploratory-only in all future reporting?
- Is the primary eyes-closed FDR-negative pattern ready for cautious interpretation with diagnostic caveats?
