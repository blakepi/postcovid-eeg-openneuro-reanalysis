# One-Shot ds007823 Results Interpretation

## Final model plan
| selected_primary_model | formula | reference_model | qc_sensitivity_models | selection_basis | diagnostic_summary | interpretation_policy |
| --- | --- | --- | --- | --- | --- | --- |
| group_plus_sex_primary | feature_value ~ group_harmonized + sex | group_only_reference | single standardized QC covariate models plus QC burden index | preapproved interpretability, sex availability, age unavailable, and lower design complexity; not p-value, q-value, effect size magnitude, or desired direction | max condition number for selected primary design=3.187; Phase 5B found simultaneous QC-adjusted tier instability; one-shot diagnostics use single-QC sensitivity terms instead. | Use group-plus-sex as primary for ds007823 eyes-closed; eyes-open remains exploratory; FDR required for positive claims. |
## Final reduced-model summary
| condition | condition_role | models | nominal_p_lt_0_05 | fdr_q_lt_0_05 | median_abs_hedges_g |
| --- | --- | --- | --- | --- | --- |
| eyes_closed | primary | 108 | 0 | 0 | 0.09407308245740682 |
| eyes_open | secondary_exploratory | 108 | 2 | 0 | 0.247601250324761 |
## Cautious interpretation
The final group-plus-sex model yielded 0 nominal and 0 FDR-corrected primary eyes-closed rows. This supports a cautious FDR-negative interpretation for the tested ds007823 primary feature set, not a claim that post-COVID status has no EEG correlates.
The secondary eyes-open model yielded 2 nominal and 0 FDR-corrected rows. Eyes-open remains exploratory; nominal-only rows are hypothesis-generating review flags only.
The simultaneous QC-adjusted Phase 5A tier is not used as the primary model because Phase 5B identified diagnostic instability. Single-QC terms are retained as sensitivity checks.
