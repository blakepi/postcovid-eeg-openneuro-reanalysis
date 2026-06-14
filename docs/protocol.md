# Protocol

## 1. Project Title

Post-COVID EEG Reproducibility Across OpenNeuro ds007823 and ds007605.

## 2. Background and Rationale

Post-COVID cognitive symptoms, fatigue, sleep disturbance, and vigilance problems are reported across heterogeneous cohorts. EEG offers interpretable physiology, but findings can be fragile when metadata, tasks, channels, preprocessing, and QC are not harmonized. This project is designed as a reproducibility-first analysis, not a biomarker-discovery shortcut.

## 3. Datasets

`ds007823` is expected to serve as the group-comparison anchor. `ds007605` is expected to serve as the symptom/vigilance anchor. These roles are anticipated only; actual participant labels, tasks, channel files, event files, and symptom variables must be verified from local metadata before analysis.

If `ds007605` does not expose usable resting-state EEG, PVT-context EEG or other verified task-context EEG will be described accurately and analyzed separately. Dataset documentation is treated as a guide, not as a substitute for local file inspection.

## 4. Primary Aim

Estimate whether planned, interpretable EEG feature families show convergent within-dataset evidence across `ds007823` and `ds007605`.

## 5. Secondary Aims

Assess symptom-linked or vigilance-linked candidate EEG features where verified metadata permit. Evaluate robustness to channel harmonization, QC thresholds, spectral estimation choices, and optional artifact-correction strategies.

## 6. Primary Hypotheses

Candidate feature families include frontal/central theta activity, EEG slowing index, posterior alpha physiology, individual alpha frequency, and aperiodic spectral exponent. These are hypotheses and planned features, not confirmed effects.

## 7. Secondary and Exploratory Hypotheses

Secondary feature families include debiased wPLI or imaginary coherence, entropy/Hjorth metrics, optional microstates, and `ds007605`-specific PVT/vigilance coupling if events and behavioral variables are usable.

## 8. Planned Analytic Cohorts

Analytic cohorts will be defined only after verified metadata review. Candidate cohorts may include post-COVID status, close-contact/control status, cognitive symptom grouping, fatigue severity, sleep-quality grouping, and PVT availability.

## 9. Planned Inclusion and Exclusion Criteria

Inclusion requires verified participant metadata, usable EEG metadata sidecars, auditable task/session labels, sufficient clean data after QC, and channel availability for the chosen feature family. Exclusion decisions must be logged with subject, dataset, phase, reason, severity, and reviewer status.

## 10. Planned EEG Preprocessing Strategy

Later phases will use MNE-Python with BIDS-aware traversal. Planned parameters are stored in `config/preprocessing.yaml`: 0.5-45 Hz bandpass, 200 Hz resampling, common-average reference, fixed-length epochs, conservative bad-channel and epoch rejection, and QC covariate extraction.

## 11. Planned Primary Feature Families

Primary features are frontal/central theta activity, slowing index, posterior alpha power, individual alpha frequency, aperiodic exponent, and conditional PVT/vigilance coupling for `ds007605`.

## 12. Planned Secondary Feature Families

Secondary features are connectivity using debiased wPLI or imaginary coherence, entropy/Hjorth metrics, optional microstates, and sensitivity pipelines using ICA, autoreject, or mne-icalabel where feasible.

## 13. Planned Statistical Models

Models will be fit within dataset first. Model A adjusts for age and sex. Model B adds QC covariates. Model C adds clinical/symptom covariates where verified. Multiple testing will use FDR within feature family.

## 14. Planned Cross-Dataset Convergence Framework

The primary cross-dataset product will be a convergence matrix of standardized within-dataset effects, confidence intervals, direction, and robustness status. Raw pooling across datasets is not the primary analysis.

## 15. Planned Sensitivity Analyses

Sensitivity analyses may vary minimum clean data duration, channel intersection, spectral estimator, relative versus absolute power, aperiodic decomposition quality thresholds, and artifact-correction strategy.

## 16. Planned Negative Controls

Negative controls may include non-hypothesized regions/bands, shuffled labels, QC-only predictors, or features expected to be insensitive to the hypothesized post-COVID domains. Controls must be specified before inspecting outcome results.

## 17. QC and Audit Gates

Audit gates require verified metadata, BIDS inventory, channel intersection, missingness summaries, exclusion logs, provenance sidecars, package versions, config paths, and a record of every assumption.

## 18. Risks and Contingencies

Key risks are missing resting-state EEG, non-harmonizable labels, channel-density mismatch, artifact differences, missing clinical covariates, optional package incompatibilities, and non-replication. Contingencies are documented in `docs/risk_register.md`.

## 19. Phase 1 and Phase 2 Decisions

Phase 1 decides dataset snapshots, metadata dictionaries, harmonization mappings, task availability, channel availability, and whether PVT metadata are usable. Phase 2 decides preprocessing implementation and QC thresholds after Phase 1 review.

## Phase 1 Verified Metadata Clarifications

`ds007823` metadata were acquired locally from OpenNeuro snapshot `ds007823:1.0.1`. Local metadata include 169 participant rows, a `group` column with candidate Covid/Control labels, `sex`, `COVID_symptoms`, `COVID_severity`, a neurological assessment phenotype table, task label `COVID`, 169 channel files, 169 event files, 169 EEG sidecars, sampling frequency 200 Hz, and reference `common`. Event metadata include `eyes_closed`, `eyes_open`, `photic_stimulation`, `recovery`, and related labels. Age was not found in the participant metadata.

`ds007605` metadata were acquired locally from OpenNeuro snapshot `ds007605:1.0.0`. Local metadata include 98 participant rows, `age`, `sex`, `group`, FACIT-Fatigue candidate `facit_f_FS`, HADS candidate columns, PSQI candidate column, `pvt_reaction_time`, task label `pvt`, 97 channel files, 97 event files, 97 EEG sidecars, sampling frequency 1000 Hz, and reference `REF`. Explicit resting-state metadata were not found in the downloaded metadata.

These are metadata-availability statements only. They do not imply any EEG result.

## Phase 2 Verified Raw Pilot Clarifications

Phase 2 selected four pilot subjects per dataset and downloaded only exact selected-subject raw pilot files. The raw-pilot download was 0.934 GB, included zero unselected-subject raw files, and remained under `data/raw_pilot/`, which is ignored by Git.

All eight primary pilot raw files loaded. The `ds007823` EDF pilot files loaded at 200 Hz with 21 EEG channels and clear raw annotation support for eyes-closed and eyes-open feasibility. The `ds007605` BrainVision pilot files loaded with 128 EEG channels and PVT event support, but conservative pilot epoch rejection retained zero clean epochs under the current amplitude threshold.

Phase 2 therefore supports ds007823 pilot expansion first. ds007605 should stay in a patch phase for QC threshold/unit review before PVT-context preprocessing is scaled. Cross-dataset convergence remains deferred pending human review of condition comparability and channel mapping.

## Phase 3A ds007823 Expanded Pilot Clarifications

Phase 3A is limited to ds007823. It expands the raw pilot to test selected-subject raw download targeting, raw reading, eyes-closed and eyes-open segmentation, conservative QC retention, threshold sensitivity, and feature-extraction readiness.

The Phase 3A pipeline treats `group_original` only as a sampling and QC attrition stratum. It does not test group differences, model disease status, or report biological EEG findings. Recovery remains secondary/deferred unless human review confirms a stable interpretation.

Phase 3A selected 32 ds007823 subjects balanced by `group_original` and sex. All selected raw files loaded at 200 Hz. Eyes-closed segmentation met the configured duration threshold in 28/32 files, and eyes-open met it in 30/32 files; therefore both primary conditions require human review before full-cohort scaling, while recovery remains deferred. At the configured 150 uV threshold, 29/32 eyes-closed rows and 24/32 eyes-open rows passed QC. Feature-readiness extraction computed 6,900 rows and failed 4 readiness rows because no epochs were retained for those condition/file combinations.

These are technical readiness statements only. They do not describe EEG group effects.

## Phase 3B ds007823 Semantic-Lock Gate

Phase 3B is ds007823-only and must not scale ds007605. Full ds007823 raw
download, preprocessing, and feature extraction require an approved semantic lock
in `config/ds007823_semantic_lock.yaml`. Pending status blocks full processing.

The Phase 3B primary clean-data metric is `effective_clean_data_seconds`, defined
as unique retained time coverage after merging overlapping retained epochs and
clipping to condition boundaries. The older epoch-count metric is retained only
as `retained_epoch_seconds_naive` for debugging.

Until human review approves group labels and condition labels, Phase 3B may only
produce technical reports, dry-run/blocked manifests, and QC readiness artifacts.
No inferential statistics, group contrasts, or scientific EEG claims are allowed.

## 20. Claims Prohibited Before Analysis

Before verified analysis, this project must not claim a COVID EEG effect, causal mechanism, diagnostic biomarker, classifier, brain damage, or replication success.

## Phase 4A ds007823 QC and Feature-Readiness Review

Phase 4A is limited to full-cohort ds007823 technical QC and feature-readiness review using Phase 3B outputs. The semantic lock is human-approved for ds007823 preprocessing/feature extraction, recovery remains deferred, and inferential statistics remain locked.

Phase 4A products include lock/input validation, raw download/read audits, condition attrition summaries, official `effective_clean_data_seconds` invariant checks, subject-condition readiness rows, feature schema/duplicate/missingness/status audits, an analytic readiness table, lightweight QC figures, a human review packet, and a Phase 4B/5 modeling-readiness recommendation.

No scientific EEG results are reported in Phase 4A. No p-values, effect sizes, classifiers, group-effect analyses, ds007605 processing, or cross-dataset convergence are run. Aperiodic proxy outputs remain readiness-only and are not final specparam outputs.

## Phase 4B ds007823 Modeling-Unlock Review

Phase 4B is a no-inference modeling-unlock review. It freezes candidate ds007823 analysis tables, records table hashes, drafts the statistical analysis plan, and audits predictor-only design matrices without outcome fitting.

Eyes-closed is the leading Phase 5 primary candidate if human review approves. Eyes-open has lower retention and should be treated as secondary, exploratory, or QC-only unless specifically approved. Recovery remains excluded/deferred. Aperiodic proxy outputs are excluded from modeling unless replaced by a final specparam/FOOOF-derived output in a later approved phase.

Age remains absent/unavailable in ds007823 metadata unless separately verified. Symptom/severity modeling, ds007605 processing, and cross-dataset convergence remain deferred. Phase 5 inference requires a separate human approval and an explicit modeling-lock update.

## Phase 5A ds007823 Modeling-Lock Gate

Phase 5A may run inferential statistics only if both human locks are satisfied:
the ds007823 semantic lock must remain `human_approved`, and
`config/ds007823_modeling_lock.yaml` must be manually updated to
`human_modeling_approved` with inference, p-values, group effect sizes, and
confidence intervals explicitly enabled.

Until that manual approval is encoded, Phase 5A is blocked. The only permitted
Phase 5A execution is lock validation plus blocked-report generation. No models,
p-values, effect sizes, confidence intervals, classifiers, recovery analyses,
aperiodic proxy models, ds007605 processing, or cross-dataset convergence are
allowed while the modeling lock is pending.

## Phase 5A ds007823 Postapproval Inference Boundary

After human modeling approval is encoded, Phase 5A remains ds007823-only. Eyes-closed is the primary condition and eyes-open is secondary/exploratory because of lower readiness and retention. Conditions must not be pooled.

Approved Phase 5A outputs are statistical group-association estimates, Hedges' g summaries, confidence intervals, p-values, FDR q-values, model diagnostics, sensitivity summaries, and QC-safe plots. They are not causal, diagnostic, biomarker, replication, or manuscript-level mechanistic claims.

Recovery, ds007605, cross-dataset convergence, classifiers, source localization, symptom/severity primary modeling, neurological-phenotype primary modeling, and final aperiodic proxy modeling remain excluded or deferred.

## Phase 5B ds007823 Statistical Review and Robustness Audit

Phase 5B is a statistical-review phase, not a manuscript interpretation phase. It reviews Phase 5A ds007823 outputs, diagnostics, sensitivity checks, robustness classifications, and interpretation-readiness categories.

Phase 5B may rerun sensitivity models using the saved Phase 5A analysis dataset, but it must not create a new primary model universe or choose thresholds/exclusions based on p-value favorability. Sensitivity results are review-only and do not replace Phase 5A primary outputs.

Eyes-closed remains the primary condition and eyes-open remains secondary/exploratory. Nominal eyes-open outputs are review flags only when FDR q-values do not survive correction.
