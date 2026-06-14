# Supplementary material for reproducible post-COVID OpenNeuro EEG analysis

## Supplementary Methods

### Analysis scope

The submission-readiness pass did not create new scientific analyses. It polished the manuscript package, verified numerical claims against generated tables, checked figure/table callouts, audited citations, and documented limitations. The inferential dataset remains ds007823. ds007605 remains deferred.

### Dataset roles

OpenNeuro ds007823 is the primary inferential dataset [@OpenNeuroDS007823]. Eyes-closed EEG is the primary condition. Eyes-open EEG is secondary/exploratory because of lower retention and weaker readiness. Recovery analyses were not included. OpenNeuro ds007605 was evaluated only as a feasibility dataset and was not used for replication or pooled inference [@openneuro_ds007605_2025].

### Preprocessing and QC details

The analysis reused auditable preprocessing and spectral-feature outputs from the completed one-shot run. QC tracked raw-load success, effective clean-data duration, rejected-epoch fraction, bad-channel fraction, and documented amplitude-based artifact handling. The final primary model did not include simultaneous QC covariates because Phase 5B review identified instability in more complex QC-adjusted tiers. Single-QC-covariate models and a QC-burden sensitivity model remain sensitivity outputs.

## Supplementary QC

The ds007823 audit identified 169 raw EDF files and loaded 169/169. The primary eyes-closed analysis included 148 participants (72 control, 76 COVID). The secondary eyes-open analysis included 46 participants (24 control, 22 COVID). The eyes-open condition was retained for transparency but not promoted to primary inference.

## Supplementary Statistical Details

The final primary formula was `feature_value ~ group_harmonized + sex`. The primary eyes-closed group-plus-sex tier included 108 models, with 0 nominal and 0 FDR-significant results. The secondary eyes-open group-plus-sex tier included 108 models, with 2 nominal and 0 FDR-significant results. Across all reduced-model fits, 1296 rows were produced, 1296 completed, 13 were nominal, and 0 survived FDR. Positive interpretation requires FDR support.

## Supplementary Tables/Figures Index

- Table 1: `results/tables/manuscript_table1_dataset_and_cohort_summary.csv`.
- Table 2: `results/tables/manuscript_table2_qc_attrition.csv`.
- Table 3: `results/tables/manuscript_table3_primary_model_results.csv`.
- Table 4: `results/tables/manuscript_table4_sensitivity_and_diagnostics.csv`.
- Table 5: `results/tables/manuscript_table5_secondary_exploratory_results.csv`.
- Figure 1: `results/figures/manuscript/fig1_study_flow.png`.
- Figure 2: `results/figures/manuscript/fig2_qc_attrition.png`.
- Figure 3: `results/figures/manuscript/fig3_primary_eyes_closed_effects_forest.png`.
- Figure 4: `results/figures/manuscript/fig4_feature_family_summary.png`.
- Figure 5: `results/figures/manuscript/fig5_sensitivity_or_diagnostics_summary.png`.

## Deferred ds007605 details

The ds007605 rescue audit did not establish inferential readiness. Raw-load success failed with 0 loaded subjects, amplitude checks failed for 4 pilot files, and epoch-retention evidence did not support a full comparable analysis. The dataset may require a separate PVT-context analysis plan and independent semantic review before it is used.

## Reproducibility details

The final one-shot workflow used the project Python environment at `C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe`. Submission-readiness checks used:

```text
python scripts\00_check_environment.py
python -m pytest
python -m ruff check .
pandoc --version
```

Pandoc was not available on PATH during this pass, so DOCX/PDF export was not attempted.

## Data and code availability

Code, derived tables, figures, manuscript drafts, and reproducibility materials are publicly available through GitHub and archived on Zenodo at DOI: 10.5281/zenodo.20692643 (https://doi.org/10.5281/zenodo.20692643). Raw EEG data are not redistributed in this repository and are available directly from OpenNeuro under accessions ds007823 and ds007605.

Release citation: Pierpoint G. Post-COVID EEG OpenNeuro Reanalysis. Zenodo. Version 1.0.2. 2026. doi:10.5281/zenodo.20692643

## Extended limitations

The principal limitations are missing age, limited clinical covariates, eyes-open attrition, no final validated aperiodic/specparam physiological analysis, no ds007605 inference, no cross-dataset convergence, sensor-space-only features, no source localization, no connectivity or microstate analysis, no classifier, possible residual confounding, and a negative conclusion bounded to this exact preprocessing and modeling plan.
