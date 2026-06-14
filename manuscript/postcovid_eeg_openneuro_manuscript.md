# Reproducible OpenNeuro EEG analysis of post-COVID group status

## Abstract

This open-data analysis evaluated whether pre-specified spectral EEG features in OpenNeuro ds007823 showed robust group-associated differences between approved control and COVID-survivor labels. The primary analysis used eyes-closed EEG and a reduced group-plus-sex model selected on diagnostic and interpretability grounds after prior QC-adjusted models showed instability. The final ds007823 group-plus-sex model found 0 nominal and 0 FDR-corrected primary eyes-closed rows, and 2 nominal and 0 FDR-corrected secondary eyes-open rows. No positive biomarker, diagnostic, or causal claim is supported. ds007605 was assessed as a bounded PVT-context rescue dataset and is reported as deferred pending separate PVT-context preprocessing and semantic review; cross-dataset convergence is deferred because ds007605 was not defensibly comparable in this run.

## Keywords

post-COVID; EEG; OpenNeuro; BIDS; reproducibility; spectral power; multiple testing

## Introduction

Post-COVID cognitive symptoms and fatigue have motivated interest in reproducible EEG markers, but public-data reuse requires careful attention to metadata, condition comparability, preprocessing, quality control, and multiplicity. This project used a conservative open-science workflow to test pre-specified spectral feature families without claiming diagnostic utility.

## Methods

### Study design and open datasets

The primary inferential dataset was OpenNeuro ds007823. OpenNeuro ds007605 was audited as a secondary PVT-context rescue dataset but was not treated as directly comparable unless technical and semantic criteria were met.

### Dataset ds007823

The ds007823 analysis used approved group labels, eyes-closed as the primary condition, eyes-open as secondary/exploratory, and excluded recovery. Age was unavailable and was not imputed.

### Dataset ds007605

The ds007605 rescue evaluated raw-load status, amplitude units, epoch-retention feasibility, PVT context, and metadata semantics. It was not forced into cross-dataset analysis.

### EEG preprocessing and features

The manuscript package reuses prior auditable preprocessing, clean-time accounting, and spectral feature extraction. Aperiodic proxy outputs were not interpreted as final aperiodic physiology.

### Statistical analysis

The final ds007823 primary model was feature value as a function of group and sex. Group-only models were retained as references, and single-QC-covariate models were used as sensitivity checks. FDR correction was applied within documented condition, family, and model-tier scopes.

## Results

### Dataset inclusion and QC

The ds007823 primary eyes-closed analysis included 148 subjects; the secondary eyes-open analysis included 46 subjects. Eyes-open was retained as exploratory because of lower readiness and attrition.

### ds007823 primary eyes-closed analysis

The final ds007823 group-plus-sex model found 0 nominal and 0 FDR-corrected primary eyes-closed rows, and 2 nominal and 0 FDR-corrected secondary eyes-open rows. The eyes-closed primary analysis therefore supports a cautious FDR-negative interpretation: no robust FDR-corrected group-associated differences were detected in the approved primary spectral feature set under the final model plan.

### ds007823 secondary eyes-open analysis

Eyes-open results are secondary/exploratory. Nominal-only rows, if present, are hypothesis-generating review flags and are not interpreted as robust group-associated differences.

### Sensitivity and diagnostics

The simultaneous QC-adjusted model tier from Phase 5A showed diagnostic instability. The one-shot reduced model plan favored the group-plus-sex model because it is preapproved, interpretable, age-free, and diagnostically simpler. QC terms are retained as sensitivity-only checks.

### ds007605 rescue and cross-dataset status

ds007605 is deferred pending separate PVT-context preprocessing and semantic review. Cross-dataset convergence is deferred because ds007605 was not defensibly comparable in this run.

## Discussion

### Principal findings

This analysis did not detect robust FDR-corrected group-associated spectral EEG differences in the primary ds007823 eyes-closed model. This is a constrained null/negative result for the tested feature set and model plan, not evidence that post-COVID status has no EEG correlates.

### Methodological implications

The workflow highlights the importance of preserving condition roles, avoiding outcome-driven model selection, documenting diagnostic instability, and separating exploratory nominal findings from FDR-supported inference.

### Limitations

Important limitations include missing age in ds007823, eyes-open attrition, absence of final aperiodic parameterization, diagnostic flags in more complex models, and ds007605 task-context/preprocessing incompatibility for direct convergence in this run.

### Future directions

Future work should use harmonized datasets with comparable resting-state conditions, validated symptom measures, robust aperiodic parameterization, and pre-registered sensitivity rules.

## Data and code availability

Code, derived tables, figures, manuscript drafts, and reproducibility materials are publicly available through GitHub and archived on Zenodo at DOI: 10.5281/zenodo.20692643 (https://doi.org/10.5281/zenodo.20692643). Raw EEG data are not redistributed in this repository and are available directly from OpenNeuro under accessions ds007823 and ds007605.

Release citation: Pierpoint G. Post-COVID EEG OpenNeuro Reanalysis. Zenodo. Version 1.0.2. 2026. doi:10.5281/zenodo.20692643


## Ethics / open-data statement

This is a secondary analysis of publicly available OpenNeuro datasets.

## Author contributions

Placeholder for author contribution statement.

## Conflicts of interest

Placeholder: the authors declare no competing interests unless otherwise specified.

## Funding

Placeholder funding statement.

## References

See `references.bib` and `docs/literature_search_log.md`.
