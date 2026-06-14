# Literature Review

## Citation Status

Internet-based citation verification was performed on 2026-06-13 using PubMed, PMC, journal pages, OpenNeuro documentation, BIDS documentation, and package documentation. This review is a Phase 0 scaffold and should be extended before formal analysis.

## 1. Post-COVID Cognitive Symptoms and Fatigue

The literature describes post-COVID cognitive complaints, fatigue, sleep disturbance, and vigilance problems across heterogeneous cohorts. Phase 0 treats those symptom domains as candidate metadata variables to verify, not as guaranteed columns in either OpenNeuro dataset.

## 2. Resting-State EEG After COVID-19

Verified post-COVID EEG studies include reports of altered resting-state rhythms in selected cohorts, including posterior alpha abnormalities and fatigue-linked findings. These reports motivate candidate features but do not establish that either target dataset contains the same cohort structure or variables.

## 3. EEG Slowing, Theta, and Alpha Abnormalities

Prior studies and reviews often discuss slowing, theta/delta abnormalities, posterior alpha physiology, and source-level rhythm differences. This project encodes slowing and alpha physiology as candidate feature families and requires QC and artifact review before interpretation.

## 4. Theta/Beta or Theta/Alpha Ratios

Theta/alpha and theta/beta ratios are planned as secondary descriptors because ratios can be sensitive to preprocessing, reference, drowsiness, and denominator instability. They should be reported with absolute and relative bandpower context.

## 5. Connectivity

Connectivity reports in post-COVID contexts are methodologically heterogeneous. If connectivity is used here, it will be secondary and will prefer debiased wPLI or imaginary coherence to reduce zero-lag volume-conduction artifacts.

## 6. Complexity, Entropy, and Microstates

Entropy, Hjorth, and microstate measures may capture temporal organization beyond bandpower, but they can be parameter-sensitive. Phase 0 marks these as secondary/exploratory.

## 7. PVT and Vigilance

PVT is a classic sustained-attention/vigilance paradigm. If `ds007605` exposes usable PVT events or behavioral scores, this project will evaluate vigilance coupling as a dataset-specific analysis rather than forcing it into both datasets.

## 8. Major Limitations in Existing Literature

Limitations include small samples, acute versus recovered versus long-COVID mixing, variable severity and hospitalization history, inconsistent fatigue/cognition measures, medication/sleep confounding, artifact vulnerability, source versus sensor differences, and incomplete replication.

## 9. Project Gap

This project addresses the gap between many plausible post-COVID EEG findings and the need for a transparent, metadata-verified, cross-dataset reproducibility workflow using open data.

## 10. How Literature Shapes Planned Features

The literature motivates frontal/central theta, slowing index, posterior alpha power, individual alpha frequency, aperiodic exponent, conditional PVT coupling, and secondary connectivity/entropy/microstates. Phase 0 explicitly does not claim that any feature is present or altered in the target datasets.

## Evidence Table

| Citation | Year | Sample | Design | EEG modality/protocol | Main EEG methods | Main findings | Limitations | Relevance to this project |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Babiloni et al. `babiloni2024postcovid` | 2024 | Post-COVID participants with brain fog and matched controls | Cross-sectional | Resting-state EEG, source rhythms | eLORETA source estimates, delta/theta/alpha/beta/gamma bands | Reported lower posterior alpha source activity in the post-COVID group, with fatigue context | Hospitalized-history cohort; source-method assumptions; not the target datasets | Motivates posterior alpha and vigilance/fatigue caution |
| Ortelli et al. `ortelli2023lowered` | 2023 | Post-COVID syndrome patients with fatigue/cognitive impairment and controls | Cross-sectional | High-density resting EEG | Source activity at rest | Reported altered delta activity in PCS with fatigue/cognitive impairment | Small sample; cohort-specific symptoms; external dataset | Motivates slowing-related features but warns against simple direction assumptions |
| Sun et al. `sun2024eeg` | 2024 | Mild SARS-CoV-2 infection cohort with cognitive outcome focus | Cross-sectional/age-dependent analysis | EEG | Oscillatory and nonlinear EEG signatures | Reported age-dependent EEG signatures related to cognitive decline | Not a direct OpenNeuro target dataset; method choices may differ | Supports age covariate and cognitive-symptom audit |
| Dinges and Powell `dinges1985pvt` | 1985 | Sustained operations performance study | Methodological | Behavioral reaction-time task | Portable simple visual reaction-time/PVT-style metrics | Established portable vigilance metrics sensitive to sustained operations | Not post-COVID and not EEG | Supports PVT/vigilance metadata plan |
| Basner et al. `basner2011pvtb` | 2011 | Sleep deprivation protocols | Validation | Brief PVT | PVT-B sensitivity metrics | Reported brief PVT validity/sensitivity to sleep deprivation | Sleep-loss context, not post-COVID | Supports cautious PVT interpretation |
| Donoghue et al. `donoghue2020specparam` | 2020 | Electrophysiology method paper | Methodological | EEG/MEG and other electrophysiology examples | Periodic/aperiodic spectral parameterization | Demonstrated separation of oscillatory peaks from aperiodic background | Method requires fit-quality audit | Supports aperiodic exponent plan |

## Citation Candidates Requiring Later Expansion

Post-COVID EEG systematic reviews, acute-COVID EEG reviews, and dataset-specific papers should be expanded in Phase 1. Candidate citations must not be promoted to final references without DOI, PMID, PMCID, or publisher verification.

