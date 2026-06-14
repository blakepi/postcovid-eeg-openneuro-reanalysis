# Reproducible spectral EEG analysis of a public post-COVID OpenNeuro cohort: QC, modeling, and cautious null findings

## Abstract

Public EEG datasets can support reproducible post-COVID research, but only when dataset semantics, preprocessing, quality control, and multiplicity are handled conservatively. We analyzed OpenNeuro ds007823, a public EEG dataset described on OpenNeuro as containing 169 EEG recordings from 83 healthy participants and 86 COVID-survivor participants [@OpenNeuroDS007823; @markiewicz2021openneuro]. The approved inferential analysis treated eyes-closed resting EEG as primary and eyes-open EEG as secondary/exploratory. After QC and feature-readiness review, the primary eyes-closed analysis included 148 participants (72 control, 76 COVID), and the secondary eyes-open analysis included 46 participants (24 control, 22 COVID). The final selected model was `feature_value ~ group_harmonized + sex`, chosen for interpretability, sex availability, age unavailability, and reduced design complexity rather than statistical significance or desired direction. In the primary eyes-closed analysis, 108 approved models yielded 0 nominal `p < 0.05` results and 0 FDR-significant results; the minimum primary p-value was 0.0965 and the minimum q-value was 0.6423. In the secondary eyes-open analysis, 108 models yielded 2 nominal results and 0 FDR-significant results; these findings are exploratory and not interpreted as robust group-associated differences. A bounded audit of OpenNeuro ds007605 [@openneuro_ds007605_2025] did not establish technical or semantic comparability with ds007823 resting-state inference, so ds007605 and cross-dataset convergence were deferred. Under this preprocessing and modeling plan, we did not detect robust FDR-corrected group-associated spectral EEG differences in the approved primary ds007823 eyes-closed feature set. This negative primary result is not evidence that post-COVID status has no EEG correlates, and it does not support biomarker, diagnostic, causal, or replication claims.

## Keywords

post-COVID; EEG; OpenNeuro; BIDS; reproducibility; spectral power; quality control; multiple testing

## Introduction

Post-COVID cognitive symptoms and fatigue have motivated interest in EEG measures, including spectral and quantitative EEG approaches. Published reports vary in cohort definition, recording context, preprocessing choices, feature definitions, and statistical adjustment, which makes cautious interpretation essential [@PostCOVIDQEEG2023]. Public-data reuse can improve transparency and reproducibility, but it also increases the burden on investigators to document metadata assumptions, condition comparability, quality-control decisions, and multiplicity.

This study was designed as a conservative open-data reanalysis rather than a biomarker-discovery exercise. The goal was to test whether pre-specified sensor-space spectral EEG features in a public post-COVID OpenNeuro cohort showed robust group-associated differences after an auditable preprocessing, QC, and modeling workflow. The analysis used BIDS-oriented data practices [@gorgolewski2016bids; @Pernet2019EEGBIDS], Python electrophysiology tooling [@Gramfort2013MNE; @appelhoff2019mnebids; @yarkoni2019pybids], and explicit FDR control. Spectral parameterization is discussed as relevant background, but final aperiodic/specparam-derived physiological claims were not made because those outputs were deferred from final modeling [@Donoghue2020Specparam].

The central claim is intentionally bounded: in ds007823, we did not detect robust FDR-corrected group-associated differences in the approved primary eyes-closed resting-state spectral EEG feature set. Secondary eyes-open results are nominal-only and exploratory. Attempts to extend inference to ds007605 remained deferred because that dataset did not meet technical and semantic comparability criteria in this run.

## Methods

### Study design and analysis status

This was a secondary analysis of public OpenNeuro EEG data. The manuscript is based on a completed one-shot analysis-to-manuscript run and a subsequent submission-readiness audit. No new inferential analyses, feature families, classifiers, recovery analyses, source localization, connectivity analyses, microstate analyses, or cross-dataset pooling were introduced during submission polishing.

### Dataset selection and roles

The primary inferential dataset was OpenNeuro ds007823, a public EEG dataset titled `A COVID-19 survivors and close contacts EEG dataset` [@OpenNeuroDS007823]. The OpenNeuro record describes 169 EEG recordings, including 83 healthy subjects and 86 COVID patients. The local pipeline audit identified 169 raw EDF files and loaded 169/169 for downstream ds007823 processing. Eyes-closed recordings were designated primary before final interpretation, eyes-open recordings were retained as secondary/exploratory, and recovery analyses were deferred.

OpenNeuro ds007605 was audited only as a bounded feasibility dataset [@openneuro_ds007605_2025]. It was not treated as a direct replication dataset because its PVT context, raw-load status, epoch-retention evidence, and metadata semantics did not establish comparability with ds007823 resting eyes-closed inference.

### Participants, groups, and covariates

The ds007823 primary eyes-closed analysis included 148 participants (72 control and 76 COVID). The secondary eyes-open analysis included 46 participants (24 control and 22 COVID). Approved harmonized group labels were used. Sex was included in the final primary model because it was available and interpretable. Age was unavailable in ds007823 and was not imputed, which is a major limitation.

### EEG preprocessing, QC, and features

The submission package reuses the prior auditable preprocessing, clean-time accounting, and spectral feature extraction outputs. Quality-control review emphasized raw-load success, effective clean time, rejected-epoch fraction, bad-channel fraction, and a documented 150 microvolt amplitude-rejection threshold where used in the preprocessing outputs. The approved final feature set focused on interpretable sensor-space spectral measures. Aperiodic proxy outputs were not interpreted as final aperiodic physiology, and final specparam/aperiodic modeling was deferred.

### Statistical analysis

The final ds007823 primary model was:

```text
feature_value ~ group_harmonized + sex
```

The model was selected on diagnostic and interpretability grounds: sex was available, age was unavailable, and a simpler group-plus-sex model avoided the design instability observed in simultaneous QC-adjusted Phase 5A tiers. The selection was not based on p-values, q-values, effect-size magnitude, or desired effect direction. Group-only models were retained as references. Single-QC-covariate models and a QC-burden model were retained as sensitivity checks, not as the primary inferential tier. FDR correction was applied within documented condition, feature-family, and model-tier scopes. Positive claims required FDR support.

### Reproducibility

The workflow used OpenNeuro/BIDS-oriented inputs, MNE-Python, MNE-BIDS, PyBIDS, pandas, statsmodels, and project scripts. Raw EEG files are not redistributed. Generated non-raw outputs, tables, figures, logs, and manuscript artifacts are organized within the repository.

## Results

### Dataset inclusion and QC

Figure 1 summarizes study flow and analysis scope. Figure 2 summarizes QC attrition by condition. Table 1 gives the dataset and cohort summary, and Table 2 gives QC attrition details. The ds007823 processing audit identified 169 raw EDF files and loaded 169/169. The final primary eyes-closed model used 148 participants (72 control, 76 COVID). The secondary eyes-open model used 46 participants (24 control, 22 COVID), supporting its exploratory status.

### Final ds007823 model choice

The selected primary model was `feature_value ~ group_harmonized + sex`. The recommendation file records the selection basis as preapproved interpretability, sex availability, age unavailability, and lower design complexity. The simultaneous QC-adjusted model tier from Phase 5A was not promoted to the primary model because prior robustness review identified diagnostic instability. QC-adjusted models were therefore handled as sensitivity-only checks.

### Primary eyes-closed analysis

Table 3 and Figure 3 report the primary eyes-closed model estimates. In the final group-plus-sex tier, 108 eyes-closed models were completed. There were 0 nominal `p < 0.05` results and 0 FDR-significant results. The minimum primary p-value was 0.0965, and the minimum q-value was 0.6423. These results support a cautious negative primary conclusion: under this preprocessing and modeling plan, we did not detect robust FDR-corrected group-associated spectral EEG differences in the approved primary eyes-closed feature set.

### Secondary exploratory eyes-open analysis

Table 5 and Figure 4 summarize secondary eyes-open results. In the final group-plus-sex tier, 108 eyes-open models were completed. There were 2 nominal `p < 0.05` results and 0 FDR-significant results. The minimum eyes-open p-value was 0.0247, and the minimum q-value was 0.6332. Because eyes-open was secondary/exploratory and no eyes-open result survived FDR correction, these rows are interpreted only as hypothesis-generating review flags.

### Sensitivity and diagnostics

Across all reduced-model fits, 1296 models were run and 1296 completed. There were 13 nominal `p < 0.05` results and 0 FDR-significant results. Table 4 and Figure 5 summarize sensitivity and diagnostic results. The sensitivity analyses did not alter the primary interpretation that no robust FDR-supported ds007823 eyes-closed group-associated spectral differences were detected.

### ds007605 rescue and cross-dataset status

The ds007605 feasibility audit did not establish readiness for inferential analysis. The rescue audit loaded 0 subjects, amplitude checks failed for 4 pilot files, and no nonzero epoch-retention evidence was available. The PVT context and metadata semantics require a separate preprocessing and semantic review before inference. Cross-dataset convergence was therefore deferred. No raw pooling was performed, and no cross-dataset replication claim is made.

## Discussion

### Principal finding

In a reproducible analysis of ds007823, we did not detect robust FDR-corrected group-associated differences in the approved primary eyes-closed resting-state spectral EEG feature set. The result is a cautious negative primary finding under a specific preprocessing, QC, feature, and modeling plan. It is not proof that post-COVID status has no EEG correlates.

### Relation to prior literature

Prior post-COVID EEG studies have reported heterogeneous findings across cohorts, tasks, symptoms, and analytic methods [@PostCOVIDQEEG2023]. The present analysis does not adjudicate that literature. Instead, it contributes a transparent public-data analysis showing that, in this dataset and under this conservative plan, primary eyes-closed spectral effects were not robust after FDR correction.

### Methodological implications

The workflow highlights several reproducibility issues that are easy to understate: condition roles should be locked before interpretation, nominal-only findings should not be promoted to conclusions, QC covariates can create diagnostic complexity, and dataset reuse requires semantic as well as technical compatibility. These considerations are especially important for public clinical EEG datasets, where metadata limitations can constrain otherwise attractive analyses.

### Limitations

The analysis has important limitations. Age was unavailable in ds007823 and could not be included as a covariate. Clinical and symptom covariates were missing or limited. Eyes-open data had lower retention and were treated as exploratory. The final analysis did not make validated aperiodic/specparam physiological claims. ds007605 was not included inferentially, and cross-dataset convergence was deferred. The analysis was limited to sensor-space spectral EEG features and did not include source localization, connectivity, microstates, classification, recovery trajectories, or diagnostic prediction. Residual confounding is possible. The negative result applies only to the tested feature set, preprocessing choices, QC rules, and final model plan.

### Future directions

Future work should prioritize harmonized post-COVID EEG datasets with comparable resting-state conditions, age and clinical covariates, richer symptom measures, and preregistered QC/sensitivity rules. ds007605 may still be useful after a dedicated PVT-context preprocessing and semantic review, but it should not be forced into resting-state convergence without evidence of comparability. Independent cohorts are required before any stronger biological, diagnostic, or translational conclusions are considered.

## Data and code availability

Code, derived tables, figures, manuscript drafts, and reproducibility materials are publicly available through GitHub and archived on Zenodo at DOI: 10.5281/zenodo.20692643 (https://doi.org/10.5281/zenodo.20692643). Raw EEG data are not redistributed in this repository and are available directly from OpenNeuro under accessions ds007823 and ds007605.

Release citation: Pierpoint G. Post-COVID EEG OpenNeuro Reanalysis. Zenodo. Version 1.0.2. 2026. doi:10.5281/zenodo.20692643


## Ethics/open-data statement

This work is a secondary analysis of publicly available OpenNeuro datasets. No new participant recruitment, intervention, or private clinical-data collection was performed for this manuscript package.

## Author contributions placeholder

Author contribution details should be completed by the human authors before submission.

## Conflicts of interest placeholder

The authors should complete the conflict-of-interest declaration before submission. No conflict statement is asserted by this automated readiness pass.

## Funding placeholder

Funding and support information should be completed by the human authors before submission.

## References

References are maintained in `references.bib`. Citation metadata for core cited sources was checked during the submission-readiness pass; journal-specific formatting remains a human submission task.
