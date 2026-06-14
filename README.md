# Post-COVID EEG Reproducibility Across OpenNeuro ds007823 and ds007605

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.20692643.svg)](https://doi.org/10.5281/zenodo.20692643)

This repository is a Phase 0 foundation for a reproducible, metadata-first EEG project evaluating whether planned, interpretable post-COVID EEG signatures can be compared across OpenNeuro `ds007823` and `ds007605`. Phase 0 builds the protocol, configs, metadata access tools, inventory scripts, harmonization scaffolding, tests, and audit documents. It does not preprocess raw EEG, compute subject-level EEG features, perform group comparisons, or report scientific findings.


## Release Status

This repository is a reviewer-facing reproducibility release. Scientific analyses and results are unchanged in v1.0.2; this release updates DOI and citation metadata only.

## Citation

Please cite the archived release:

Pierpoint G. Post-COVID EEG OpenNeuro Reanalysis. Zenodo. Version 1.0.2. 2026. doi:10.5281/zenodo.20692643

DOI: https://doi.org/10.5281/zenodo.20692643

## Data and Code Availability

Code, derived tables, figures, manuscript drafts, and reproducibility materials are available in this repository and archived on Zenodo at https://doi.org/10.5281/zenodo.20692643.

Raw EEG data are not redistributed in this repository. Raw data are available directly from OpenNeuro under accessions ds007823 and ds007605.

## Current Phase

Phase 5B package added: ds007823 statistical review, diagnostic flagging,
robustness/sensitivity audit, and interpretation-readiness classification of
Phase 5A outputs. Phase 5B does not process ds007605, run cross-dataset
convergence, analyze recovery, train classifiers, model aperiodic proxy outputs
as final features, or make biomarker/causal/manuscript-level claims.

## Datasets

- `ds007823`: planned group-comparison anchor; all cohort labels and task availability must be verified from local metadata.
- `ds007605`: planned symptom/vigilance anchor; resting-state, PVT, symptom, and event availability must be verified from local metadata.

Raw data are not redistributed by this repository. Large raw EEG files should remain local and outside version control.

## Planned Phases

1. Phase 0: repository, protocol, configs, metadata access, inventory, harmonization skeleton, tests.
2. Phase 1: verified metadata download, BIDS inventory review, data dictionary, harmonization decisions.
3. Phase 2: raw EEG access plan, preprocessing implementation, QC gates, no inferential claims.
4. Phase 3: candidate feature extraction after QC review.
5. Phase 4: dataset-specific models and effect sizes.
6. Phase 5: cross-dataset convergence matrix.
7. Phase 6: sensitivity analyses.
8. Phase 7: negative controls and robustness audits.
9. Phase 8: reproducibility packaging.
10. Phase 9: manuscript/report drafting.
11. Phase 10: final audit and release.

## Repository Structure

- `config/`: dataset, path, preprocessing, feature, and statistics plans.
- `docs/`: protocol, literature/methodology reviews, decision logs, risk register, phase checklists.
- `src/postcovid_eeg/`: reusable Phase 0 Python utilities.
- `scripts/`: command-line entry points for environment checks, metadata access, inventory, harmonization, and reporting.
- `tests/`: unit tests using mock tables and synthetic PSD arrays.
- `data/`: local metadata and data folders; raw/interim/processed data are ignored.
- `results/`: generated tables, logs, and reports; ignored except placeholder files.

## Environment Setup

```bash
python -m pip install -e .[dev]
```

Optional EEG packages for later phases are declared under `optional-eeg`:

```bash
python -m pip install -e .[dev,optional-eeg]
```

A conda-style fallback is available:

```bash
conda env create -f environment.yml
conda activate postcovid-eeg-reproducibility
```

## Phase 0 Commands

```bash
python scripts/00_check_environment.py
python scripts/01_download_metadata.py --dataset ds007823
python scripts/01_download_metadata.py --dataset ds007605
python scripts/01_download_metadata.py --dataset all --dry-run
python scripts/02_bids_inventory.py --dataset ds007823
python scripts/02_bids_inventory.py --dataset ds007605
python scripts/03_harmonize_metadata.py --dataset all
python scripts/04_generate_phase0_report.py
pytest
ruff check .
```

`make phase0` runs environment check, metadata download dry-run, inventory if metadata exists, harmonization if participants files exist, and report generation.

## Phase 1 Commands

On this Windows/OneDrive machine, Phase 1 used a short-path uv virtual environment to avoid local `.venv` long-path failures:

```bash
uv venv --python 3.11 C:\Users\gbp34\.venvs\postcovid-eeg-py311
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python -m pip install -e . pytest ruff ipykernel
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/00_check_environment.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/01_download_metadata.py --dataset all
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/02_bids_inventory.py --dataset all
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/03_harmonize_metadata.py --dataset all
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/05_generate_phase1_report.py
```

The Makefile can use that interpreter explicitly:

```bash
make PY=C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python phase1
```

## Phase 2 Commands

Phase 2 remains a small raw-data pilot. The dry-run step is safe by default; raw download requires explicit `--execute`.

```bash
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/06_select_pilot_subjects.py --dataset all
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/07_download_raw_pilot.py --dataset all --dry-run
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/07_download_raw_pilot.py --dataset all --execute
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/08_validate_raw_pilot.py --dataset all
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/09_run_pilot_preprocessing.py --dataset all
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/10_run_feature_smoke_test.py --dataset all
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/11_generate_phase2_report.py
```

## Phase 3A Commands

Phase 3A is ds007823-only. The aggregate `make phase3a` target stops after dry-run and reporting; raw execution remains explicit.

```bash
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/12_phase3a_select_ds007823_subjects.py --n 32
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/13_phase3a_download_ds007823.py --dry-run
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/13_phase3a_download_ds007823.py --execute
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/14_phase3a_validate_ds007823_raw.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/15_phase3a_run_ds007823_preprocessing.py --threshold-sensitivity
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/16_phase3a_extract_ds007823_features.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/17_phase3a_generate_reports.py
```

## Phase 3B Commands

Phase 3B is ds007823-only. The aggregate `make phase3b` target validates the
semantic lock and generates reports, but it does not download full raw data or
run full preprocessing while the semantic lock is pending.

```bash
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/12_validate_ds007823_semantic_lock.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/18_generate_phase3b_report.py
```

Only after explicit human approval is encoded in the semantic lock should the
full-cohort commands be run:

```bash
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/13_download_ds007823_full_raw.py --dry-run
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/13_download_ds007823_full_raw.py --execute
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/14_validate_ds007823_full_raw.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/15_preprocess_ds007823_full.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/16_extract_ds007823_features.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/17_audit_ds007823_phase3b_outputs.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/18_generate_phase3b_report.py
```

## Phase 4A Commands

Phase 4A is ds007823-only QC/readiness review from Phase 3B outputs. It does
not touch raw EEG files except for git-ignore status checks, and it does not run
inference.

```bash
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/20_validate_phase4a_lock_and_inputs.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/21_run_ds007823_qc_review.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/22_run_ds007823_feature_readiness_review.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/23_generate_phase4a_qc_figures.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/24_generate_phase4a_report.py
```

The aggregate Make target is:

```bash
make PY=C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python phase4a
```

## Phase 4B Commands

Phase 4B is a no-inference modeling-unlock review. It freezes ds007823 candidate
tables and audits predictor-only design matrices without fitting outcome models.

```bash
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/25_validate_modeling_lock.py --dataset ds007823
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/26_build_ds007823_model_candidate_tables.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/27_audit_ds007823_feature_readiness_for_modeling.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/28_build_ds007823_design_matrix_audit.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/29_generate_phase4b_modeling_unlock_report.py
```

The aggregate Make target is:

```bash
make PY=C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python phase4b
```

## Phase 5A Commands

Phase 5A is guarded by the human modeling-approval lock. The validator must pass
before any dataset construction, design audit, model fitting, sensitivity,
figure, or reporting command runs.

```bash
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/30_validate_phase5a_modeling_lock.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/31_build_phase5a_analysis_dataset.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/32_audit_phase5a_designs.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/33_run_phase5a_inference.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/34_summarize_phase5a_sensitivity.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/35_make_phase5a_figures.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/36_generate_phase5a_report.py
```

The aggregate Make target is lock-gated:

```bash
make PY=C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python phase5a-postapproval
```

## Phase 5B Commands

Phase 5B reviews Phase 5A ds007823 outputs only. It validates inputs, reviews
diagnostics, runs review-only robustness/sensitivity checks, classifies
robustness and interpretation readiness, and writes conservative human-review
reports.

```bash
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/34_validate_phase5b_inputs.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/35_review_phase5a_results.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/36_run_phase5b_sensitivity.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/37_classify_phase5b_robustness.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/38_generate_phase5b_report.py
```

The aggregate Make target is:

```bash
make PY=C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python phase5b
```

## One-Shot Analysis-to-Manuscript Commands

The one-shot layer creates new outputs without deleting prior phase artifacts. It
finalizes a ds007823 reduced-model review, attempts a bounded ds007605 rescue,
defers cross-dataset convergence unless defensible, and writes manuscript
drafts/tables/figures with cautious language.

```bash
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/50_one_shot_validate_inputs.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/51_one_shot_ds007823_final_analysis.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/52_one_shot_ds007605_rescue.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/53_one_shot_cross_dataset.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/54_one_shot_make_figures_tables.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/55_one_shot_make_manuscript.py
C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python scripts/56_one_shot_final_report.py
```

The aggregate Make target is:

```bash
make PY=C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python one-shot
```

## Reproducibility Principles

Every generated table/report should record provenance, including generation time, Python version, package versions where feasible, config paths, git commit if available, and dataset accession/snapshot where available. Scripts are designed to fail loudly or record clear warnings when expected metadata are absent.

## Phase Boundary

Use language such as planned analysis, candidate feature, metadata to be verified, anticipated cohort variable, hypothesis, and audit requirement. Do not claim COVID-related EEG effects until later phases complete verified preprocessing, QC, modeling, and sensitivity audits.
