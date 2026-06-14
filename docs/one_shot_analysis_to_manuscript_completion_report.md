# One-Shot Analysis-to-Manuscript Completion Report

## Environment
- branch: `one-shot-analysis-to-manuscript`
- git commit: `unavailable`
- python: `C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe`
## ds007823 final model plan
| selected_primary_model | formula | reference_model | qc_sensitivity_models | selection_basis | diagnostic_summary | interpretation_policy |
| --- | --- | --- | --- | --- | --- | --- |
| group_plus_sex_primary | feature_value ~ group_harmonized + sex | group_only_reference | single standardized QC covariate models plus QC burden index | preapproved interpretability, sex availability, age unavailable, and lower design complexity; not p-value, q-value, effect size magnitude, or desired direction | max condition number for selected primary design=3.187; Phase 5B found simultaneous QC-adjusted tier instability; one-shot diagnostics use single-QC sensitivity terms instead. | Use group-plus-sex as primary for ds007823 eyes-closed; eyes-open remains exploratory; FDR required for positive claims. |
## ds007823 final results
| metric | value |
| --- | --- |
| primary_eyes_closed_models | 108 |
| primary_eyes_closed_nominal_p_lt_0_05 | 0 |
| primary_eyes_closed_fdr_q_lt_0_05 | 0 |
| secondary_eyes_open_models | 108 |
| secondary_eyes_open_nominal_p_lt_0_05 | 2 |
| secondary_eyes_open_fdr_q_lt_0_05 | 0 |
## ds007605 outcome
| criterion | passed | evidence |
| --- | --- | --- |
| raw_load_success | False | loaded_subjects=0 |
| eeg_units_plausible | False | microvolt distribution checked from pilot raw files |
| epoch_retention_nonzero | False | subjects_with_nonzero_retention=0 |
| condition_or_pvt_window_defensible | True | PVT context exists but is not resting-state comparable |
| group_or_symptom_semantics_defensible | True | metadata group/fatigue/PVT fields require separate semantic review |
| full_ds007605_analysis_ready | False | Pilot rescue produced technical information, but ds007605 remains PVT-context/pilot-only and not comparable to ds007823 resting eyes-closed inference in this run. |
## Cross-dataset outcome
| component | status | notes |
| --- | --- | --- |
| ds007823 | included_primary | Final reduced model and manuscript synthesis completed. |
| ds007605 | deferred | PVT-context rescue does not establish direct comparability in this run. |
| cross_dataset_convergence | deferred | No raw pooling; convergence requires defensible comparable within-dataset effects. |
## Manuscript package
- `manuscript/postcovid_eeg_openneuro_manuscript.md`
- `manuscript/postcovid_eeg_openneuro_supplement.md`
- `manuscript/manuscript_asset_index.md`
## Output manifest
| path | exists | size_bytes |
| --- | --- | --- |
| docs/one_shot_analysis_work_log.md | True | 724 |
| docs/one_shot_cross_dataset_deferred_report.md | True | 713 |
| docs/one_shot_ds007605_deferred_report.md | True | 1073 |
| docs/one_shot_ds007605_rescue_plan.md | True | 1740 |
| docs/one_shot_ds007823_results_interpretation.md | True | 1809 |
| docs/one_shot_input_artifact_summary.md | True | 1947 |
| docs/one_shot_literature_update.md | True | 399 |
| docs/phase_6_ds007823_interpretation_or_revision_recommendation.md | True | 683 |
| manuscript/manuscript_asset_index.md | True | 1187 |
| manuscript/postcovid_eeg_openneuro_manuscript.md | True | 5847 |
| manuscript/postcovid_eeg_openneuro_supplement.md | True | 542 |
| results/figures/manuscript/fig1_study_flow.png | True | 42505 |
| results/figures/manuscript/fig2_qc_attrition.png | True | 62957 |
| results/figures/manuscript/fig3_primary_eyes_closed_effects_forest.png | True | 146682 |
| results/figures/manuscript/fig4_feature_family_summary.png | True | 58164 |
| results/figures/manuscript/fig5_sensitivity_or_diagnostics_summary.png | True | 39582 |
| results/tables/manuscript_table1_dataset_and_cohort_summary.csv | True | 438 |
| results/tables/manuscript_table2_qc_attrition.csv | True | 512 |
| results/tables/manuscript_table3_primary_model_results.csv | True | 55547 |
| results/tables/manuscript_table4_sensitivity_and_diagnostics.csv | True | 292 |
| results/tables/manuscript_table5_secondary_exploratory_results.csv | True | 56570 |
| results/tables/markdown/table1_dataset_and_cohort_summary.md | True | 505 |
| results/tables/markdown/table2_qc_attrition.md | True | 645 |
| results/tables/markdown/table3_primary_model_results.md | True | 45423 |
| results/tables/markdown/table4_sensitivity_and_diagnostics.md | True | 343 |
| results/tables/markdown/table5_secondary_exploratory_results.md | True | 46155 |
| results/tables/one_shot_cross_dataset_status.csv | True | 317 |
| results/tables/one_shot_ds007605_amplitude_unit_audit.csv | True | 1014 |
| results/tables/one_shot_ds007605_epoch_retention_diagnostic.csv | True | 1109 |
| results/tables/one_shot_ds007605_rescue_decision.csv | True | 621 |
| results/tables/one_shot_ds007605_rescue_input_audit.csv | True | 626 |
| results/tables/one_shot_ds007823_design_diagnostics.csv | True | 3841 |
| results/tables/one_shot_ds007823_feature_family_summary.csv | True | 695 |
| results/tables/one_shot_ds007823_final_model_recommendation.csv | True | 731 |
| results/tables/one_shot_ds007823_final_results_summary.csv | True | 193 |
| results/tables/one_shot_ds007823_model_plan_comparison.csv | True | 255 |
| results/tables/one_shot_ds007823_primary_eyes_closed_summary.csv | True | 56474 |
| results/tables/one_shot_ds007823_qc_attrition_summary.csv | True | 512 |
| results/tables/one_shot_ds007823_reduced_model_diagnostics.csv | True | 494127 |
| results/tables/one_shot_ds007823_reduced_model_fdr_results.csv | True | 715502 |
| results/tables/one_shot_ds007823_reduced_model_results.csv | True | 604338 |
| results/tables/one_shot_ds007823_secondary_eyes_open_summary.csv | True | 57247 |
| results/tables/one_shot_input_artifact_audit.csv | True | 1282 |
| results/tables/one_shot_manuscript_figure_manifest.csv | True | 1360 |
## Cautious scientific interpretation
No robust FDR-corrected group-associated spectral differences were detected in the final ds007823 primary eyes-closed model. This is a constrained FDR-negative result for the tested features/model, not evidence that post-COVID status has no EEG correlates. Eyes-open remains exploratory and ds007605 is deferred.
