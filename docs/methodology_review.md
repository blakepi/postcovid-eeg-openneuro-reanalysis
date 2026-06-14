# Methodology Review

## 1. BIDS and OpenNeuro Reuse Principles

BIDS standardizes file names, sidecars, tabular metadata, and modality-specific requirements. EEG-BIDS specifies EEG sidecars, channel/electrode files, coordinate systems, and raw formats. OpenNeuro supports BIDS-oriented sharing and reuse. This project therefore starts with metadata and sidecar verification before raw EEG loading.

## 2. MNE-Python and BIDS-Aware EEG Processing

MNE-Python and MNE-BIDS provide the planned processing and BIDS traversal ecosystem. Phase 0 only checks importability and stores planned parameters; later phases will use these tools after metadata and task availability are audited.

## 3. Conservative EEG Preprocessing

The primary planned pipeline uses common-average reference, 0.5-45 Hz bandpass, 200 Hz resampling, fixed-length epochs, and explicit QC covariates. These settings remain planned/unverified until raw file sampling rates, channels, and tasks are inspected.

## 4. Bad-Channel Detection and Epoch Rejection

Bad-channel and epoch rejection can create group artifacts if applied unevenly. Later phases must log bad-channel fraction, rejected-epoch fraction, and clean data seconds for use as QC covariates.

## 5. ICA and Automated Component Labeling

ICA and mne-icalabel are planned sensitivity methods, not the primary Phase 0 path. They require enough channels, stable preprocessing, and reviewable component decisions.

## 6. Autoreject

Autoreject may provide scalable trial rejection and repair, but it can change retained data differently across groups. It is planned as a sensitivity analysis with explicit thresholds and logs.

## 7. Welch PSD Versus Multitaper PSD

Welch PSD is simple and reproducible; multitaper can reduce variance but introduces bandwidth choices. Later phases should specify estimator, window length, overlap, and frequency resolution before feature extraction.

## 8. Absolute Versus Relative Bandpower

Absolute power can be affected by impedance, amplifier, reference, and preprocessing. Relative power can obscure broadband shifts and denominator effects. Both should be interpreted with QC and aperiodic context.

## 9. Aperiodic/Periodic Spectral Parameterization

Specparam/FOOOF-style decomposition helps separate oscillatory peaks from the aperiodic background. Fit range, peak constraints, and quality checks must be predefined and logged.

## 10. Individual Alpha Frequency

Individual alpha frequency can be more physiologically specific than fixed 8-13 Hz alpha, but it requires adequate posterior SNR and peak-detection quality checks.

## 11. Connectivity

Naive coherence is vulnerable to volume conduction. Debiased wPLI and imaginary coherence are preferable secondary metrics because they reduce zero-lag coupling artifacts, though they can also discard true zero-lag physiology.

## 12. Microstates

Microstates are potentially useful for resting-state temporal dynamics, but clustering choices, referencing, preprocessing, and template selection can drive results. They remain exploratory here.

## 13. PVT Behavioral Metrics

PVT metrics commonly include response time, lapses, fastest/slowest response summaries, false starts, and time-on-task effects. Phase 1 must verify whether PVT events or behavioral files are available in `ds007605`.

## 14. Robust Linear Models and Effect Sizes

Dataset-specific robust linear models will precede cross-dataset convergence. Planned summaries include standardized beta, partial r, Hedges g where appropriate, confidence intervals, and FDR control within feature family.

## 15. Cross-Dataset Replication

The convergence framework compares direction, magnitude, uncertainty, and robustness across datasets after separate within-dataset analyses. Raw pooling is not the primary inference strategy.

## 16. Negative Controls

Negative controls should be selected before outcome inspection and may include non-hypothesized bands/regions, label shuffles, or QC-only predictors.

## 17. Decision Summary

| Decision | Planned Choice | Rationale | Status |
| --- | --- | --- | --- |
| Diagnostic framing | Avoid diagnostic-classifier framing | Phase 0 cannot support diagnostic claims | accepted |
| Primary features | Interpretable spectral features | More reproducible and auditable than opaque models | accepted |
| Cross-dataset strategy | Common-channel harmonization and within-dataset effects | Avoids misleading raw pooling | accepted |
| Aperiodic decomposition | Primary/major secondary candidate | Addresses broadband confounding in bandpower | planned |
| Connectivity/microstates | Secondary/exploratory | Higher sensitivity to preprocessing and parameter choices | planned |
| Metadata access | Metadata-first download strategy | Prevents accidental full raw download | accepted |

