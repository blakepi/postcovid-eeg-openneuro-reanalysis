# One-Shot Input Artifact Summary

## Summary
| metric | value | notes |
| --- | --- | --- |
| required_artifacts | 16 | One-shot startup inputs |
| missing_or_failed | 0 | Hard blocker if nonzero |
| phase5b_diagnostic_issue | QC-adjusted tier condition-number/influence instability | Resolved by reduced-model review |
## Artifact audit
| path | exists | kind | rows | columns | status | notes |
| --- | --- | --- | --- | --- | --- | --- |
| docs/phase_5a_ds007823_postapproval_completion_report.md | True | md |  |  | pass |  |
| docs/phase_5a_ds007823_results_review_packet.md | True | md |  |  | pass |  |
| docs/phase_5b_ds007823_statistical_review_completion_report.md | True | md |  |  | pass |  |
| docs/phase_5b_ds007823_human_statistical_review_packet.md | True | md |  |  | pass |  |
| docs/phase_6_ds007823_interpretation_or_revision_recommendation.md | True | md |  |  | pass |  |
| results/tables/phase5a_ds007823_fdr_results.csv | True | csv | 648.0 | 32.0 | pass |  |
| results/tables/phase5a_ds007823_model_diagnostics.csv | True | csv | 648.0 | 28.0 | pass |  |
| results/tables/phase5b_ds007823_diagnostic_summary.csv | True | csv | 6.0 | 15.0 | pass |  |
| results/tables/phase5b_ds007823_robustness_classification.csv | True | csv | 648.0 | 48.0 | pass |  |
| results/tables/phase5b_ds007823_interpretation_readiness.csv | True | csv | 11.0 | 7.0 | pass |  |
| results/tables/phase4b_ds007823_model_candidate_features_long.csv | True | csv | 20952.0 | 37.0 | pass |  |
| results/tables/phase4a_ds007823_analytic_readiness_table.csv | True | csv | 22310.0 | 20.0 | pass |  |
| results/tables/phase3b_ds007823_full_preprocessing_qc.csv | True | csv | 338.0 | 30.0 | pass |  |
| config/ds007823_modeling_lock.yaml | True | yaml |  |  | pass |  |
| config/ds007823_phase5a_inference.yaml | True | yaml |  |  | pass |  |
| config/ds007823_phase5b_statistical_review.yaml | True | yaml |  |  | pass |  |
