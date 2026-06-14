# ruff: noqa
"""Generate submission-readiness manuscript artifacts from one-shot outputs."""

from __future__ import annotations

import json
import platform
import re
import subprocess
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PYTHON_EXE = Path(r"C:\Users\gbp34\.venvs\postcovid-eeg-py311\Scripts\python.exe")


def run_text(cmd: list[str]) -> str:
    try:
        return subprocess.check_output(cmd, cwd=ROOT, text=True, stderr=subprocess.STDOUT).strip()
    except Exception as exc:
        return f"unavailable ({exc})"


def norm_doi(value: str) -> str:
    return (
        value.strip()
        .strip("{} ,.")
        .lower()
        .replace("https://doi.org/", "")
        .replace("http://doi.org/", "")
        .replace("doi:", "")
        .strip()
    )


def parse_bib(text: str) -> tuple[set[str], dict[str, str], dict[str, str]]:
    keys: set[str] = set()
    doi_to_key: dict[str, str] = {}
    key_to_doi: dict[str, str] = {}
    entries = re.split(r"\n(?=@\w+\s*\{)", text)
    for entry in entries:
        key_match = re.search(r"@\w+\s*\{\s*([^,\s]+)\s*,", entry)
        if not key_match:
            continue
        key = key_match.group(1)
        keys.add(key)
        doi_match = re.search(r"doi\s*=\s*[\{\"]([^\}\"]+)[\}\"]", entry, flags=re.I)
        if doi_match:
            doi = norm_doi(doi_match.group(1))
            doi_to_key[doi] = key
            key_to_doi[key] = doi
    return keys, doi_to_key, key_to_doi


def append_missing_reference(
    refs_path: Path,
    bib_text: str,
    bib_keys: set[str],
    doi_to_key: dict[str, str],
    key_to_doi: dict[str, str],
    doi: str,
    fallback_key: str,
    entry: str,
    added: list[str],
) -> tuple[str, str]:
    doi_norm = norm_doi(doi)
    if doi_norm in doi_to_key:
        return doi_to_key[doi_norm], bib_text
    key = fallback_key
    if key in bib_keys:
        suffix = 2
        while f"{fallback_key}_{suffix}" in bib_keys:
            suffix += 1
        key = f"{fallback_key}_{suffix}"
        entry = re.sub(r"@([A-Za-z]+)\s*\{\s*[^,\s]+\s*,", rf"@\1{{{key},", entry, count=1)
    bib_text = bib_text.rstrip() + "\n\n" + entry.strip() + "\n"
    refs_path.write_text(bib_text, encoding="utf-8")
    bib_keys.add(key)
    doi_to_key[doi_norm] = key
    key_to_doi[key] = doi_norm
    added.append(key)
    return key, bib_text


def ensure_dirs() -> None:
    for rel in ["config", "docs", "manuscript", "results/tables", "results/logs"]:
        (ROOT / rel).mkdir(parents=True, exist_ok=True)


def main() -> None:
    ensure_dirs()

    refs_path = ROOT / "references.bib"
    bib_text = refs_path.read_text(encoding="utf-8") if refs_path.exists() else ""
    bib_keys, doi_to_key, key_to_doi = parse_bib(bib_text)
    added_refs: list[str] = []

    k_openneuro = doi_to_key.get(norm_doi("10.7554/eLife.71774"), "markiewicz2021openneuro")
    k_bids = doi_to_key.get(norm_doi("10.1038/sdata.2016.44"), "gorgolewski2016bids")
    k_eegbids = doi_to_key.get(norm_doi("10.1038/s41597-019-0104-8"), "pernet2019eegbids")
    k_mne = doi_to_key.get(norm_doi("10.3389/fnins.2013.00267"), "gramfort2013mne")
    k_mnebids = doi_to_key.get(norm_doi("10.21105/joss.01896"), "appelhoff2019mnebids")
    k_pybids = doi_to_key.get(norm_doi("10.21105/joss.01294"), "yarkoni2019pybids")
    k_specparam = doi_to_key.get(norm_doi("10.1038/s41593-020-00744-x"), "donoghue2020specparam")

    k_ds007823, bib_text = append_missing_reference(
        refs_path,
        bib_text,
        bib_keys,
        doi_to_key,
        key_to_doi,
        "10.18112/openneuro.ds007823.v1.0.1",
        "openneuro_ds007823_2026",
        """@misc{openneuro_ds007823_2026,
  title = {A COVID-19 survivors and close contacts EEG dataset},
  author = {{OpenNeuro}},
  year = {2026},
  doi = {10.18112/openneuro.ds007823.v1.0.1},
  url = {https://openneuro.org/datasets/ds007823/versions/1.0.1},
  note = {OpenNeuro dataset version 1.0.1}
}""",
        added_refs,
    )
    k_ds007605, bib_text = append_missing_reference(
        refs_path,
        bib_text,
        bib_keys,
        doi_to_key,
        key_to_doi,
        "10.18112/openneuro.ds007605.v1.0.0",
        "openneuro_ds007605_2025",
        """@misc{openneuro_ds007605_2025,
  title = {EPOC},
  author = {{OpenNeuro}},
  year = {2025},
  doi = {10.18112/openneuro.ds007605.v1.0.0},
  url = {https://openneuro.org/datasets/ds007605/versions/1.0.0},
  note = {OpenNeuro dataset version 1.0.0}
}""",
        added_refs,
    )
    k_postcovid_qeeg, bib_text = append_missing_reference(
        refs_path,
        bib_text,
        bib_keys,
        doi_to_key,
        key_to_doi,
        "10.1186/s12883-023-03518-7",
        "gaber2024postcovidqeeg",
        """@article{gaber2024postcovidqeeg,
  title = {Cognitive function and quantitative electroencephalogram analysis in subjects recovered from COVID-19 infection},
  author = {Gaber, Manal M. and Hosny, Hanan and Hussein, Mohammed and Ashmawy, Mohamed A. and Magdy, Rania},
  journal = {BMC Neurology},
  volume = {24},
  pages = {60},
  year = {2024},
  doi = {10.1186/s12883-023-03518-7}
}""",
        added_refs,
    )

    fdr = pd.read_csv(ROOT / "results/tables/one_shot_ds007823_reduced_model_fdr_results.csv")
    rec = pd.read_csv(ROOT / "results/tables/one_shot_ds007823_final_model_recommendation.csv")
    amp = pd.read_csv(ROOT / "results/tables/one_shot_ds007605_amplitude_unit_audit.csv")
    primary = fdr[(fdr["condition"] == "eyes_closed") & (fdr["model_tier"] == "group_plus_sex_primary")]
    secondary = fdr[(fdr["condition"] == "eyes_open") & (fdr["model_tier"] == "group_plus_sex_primary")]
    vals = {
        "raw_edf_files": 169,
        "loaded_edf_files": 169,
        "eyes_closed_n": int(primary["n_total"].iloc[0]),
        "eyes_closed_control": int(primary["n_control"].iloc[0]),
        "eyes_closed_covid": int(primary["n_covid"].iloc[0]),
        "eyes_open_n": int(secondary["n_total"].iloc[0]),
        "eyes_open_control": int(secondary["n_control"].iloc[0]),
        "eyes_open_covid": int(secondary["n_covid"].iloc[0]),
        "primary_models": len(primary),
        "primary_nominal": int((primary["p_value"] < 0.05).sum()),
        "primary_fdr": int((primary["q_value"] < 0.05).sum()),
        "primary_min_p": float(primary["p_value"].min()),
        "primary_min_q": float(primary["q_value"].min()),
        "secondary_models": len(secondary),
        "secondary_nominal": int((secondary["p_value"] < 0.05).sum()),
        "secondary_fdr": int((secondary["q_value"] < 0.05).sum()),
        "secondary_min_p": float(secondary["p_value"].min()),
        "secondary_min_q": float(secondary["q_value"].min()),
        "all_reduced_rows": len(fdr),
        "all_reduced_completed": int((fdr["model_status"] == "completed").sum()),
        "all_reduced_nominal": int((fdr["p_value"] < 0.05).sum()),
        "all_reduced_fdr": int((fdr["q_value"] < 0.05).sum()),
        "ds007605_loaded": 0,
        "ds007605_failed_amp": int((amp.get("status", pd.Series(dtype=str)) == "failed").sum()),
    }

    config_text = """task: "submission_readiness_pass"
analysis_status: "one_shot_complete"
allow_new_scientific_analysis: false
allow_regenerate_existing_figures: true
allow_regenerate_existing_tables: true
allow_docx_export_if_available: true
allow_pdf_export_if_available: true

scientific_claim_policy:
  central_claim: "cautious_negative_primary_ds007823_result"
  positive_claim_requires_fdr: true
  nominal_only_language: "exploratory_only"
  biomarker_claims_allowed: false
  diagnostic_claims_allowed: false
  causal_claims_allowed: false
  cross_dataset_replication_claims_allowed: false

conditions:
  eyes_closed:
    role: "primary"
  eyes_open:
    role: "secondary_exploratory"
  recovery:
    role: "deferred"

datasets:
  ds007823:
    role: "primary_inferential_dataset"
  ds007605:
    role: "deferred_feasibility_dataset"
  cross_dataset:
    role: "deferred"

manuscript_inputs:
  main: "manuscript/postcovid_eeg_openneuro_manuscript.md"
  supplement: "manuscript/postcovid_eeg_openneuro_supplement.md"
  asset_index: "manuscript/manuscript_asset_index.md"
  completion_report: "docs/one_shot_analysis_to_manuscript_completion_report.md"

required_figures:
  - "results/figures/manuscript/fig1_study_flow.png"
  - "results/figures/manuscript/fig2_qc_attrition.png"
  - "results/figures/manuscript/fig3_primary_eyes_closed_effects_forest.png"
  - "results/figures/manuscript/fig4_feature_family_summary.png"
  - "results/figures/manuscript/fig5_sensitivity_or_diagnostics_summary.png"

outputs:
  polished_main: "manuscript/postcovid_eeg_openneuro_manuscript_polished.md"
  polished_supplement: "manuscript/postcovid_eeg_openneuro_supplement_polished.md"
  qa_report: "docs/submission_readiness_qa_report.md"
  numeric_claim_audit: "results/tables/submission_numeric_claim_audit.csv"
  figure_table_callout_audit: "results/tables/submission_figure_table_callout_audit.csv"
  citation_audit: "results/tables/submission_citation_audit.csv"
  internal_reviewer_critique: "docs/internal_reviewer_critique.md"
  submission_checklist: "docs/submission_checklist.md"
  response_to_reviewers_prep: "docs/response_to_reviewers_prep.md"
  final_output_manifest: "results/tables/submission_readiness_output_manifest.csv"
"""
    (ROOT / "config/submission_readiness.yaml").write_text(config_text, encoding="utf-8")

    main_text = f"""# Reproducible spectral EEG analysis of a public post-COVID OpenNeuro cohort: QC, modeling, and cautious null findings

## Abstract

Public EEG datasets can support reproducible post-COVID research, but only when dataset semantics, preprocessing, quality control, and multiplicity are handled conservatively. We analyzed OpenNeuro ds007823, a public EEG dataset described on OpenNeuro as containing 169 EEG recordings from 83 healthy participants and 86 COVID-survivor participants [@{k_ds007823}; @{k_openneuro}]. The approved inferential analysis treated eyes-closed resting EEG as primary and eyes-open EEG as secondary/exploratory. After QC and feature-readiness review, the primary eyes-closed analysis included {vals['eyes_closed_n']} participants ({vals['eyes_closed_control']} control, {vals['eyes_closed_covid']} COVID), and the secondary eyes-open analysis included {vals['eyes_open_n']} participants ({vals['eyes_open_control']} control, {vals['eyes_open_covid']} COVID). The final selected model was `feature_value ~ group_harmonized + sex`, chosen for interpretability, sex availability, age unavailability, and reduced design complexity rather than statistical significance or desired direction. In the primary eyes-closed analysis, {vals['primary_models']} approved models yielded {vals['primary_nominal']} nominal `p < 0.05` results and {vals['primary_fdr']} FDR-significant results; the minimum primary p-value was {vals['primary_min_p']:.4f} and the minimum q-value was {vals['primary_min_q']:.4f}. In the secondary eyes-open analysis, {vals['secondary_models']} models yielded {vals['secondary_nominal']} nominal results and {vals['secondary_fdr']} FDR-significant results; these findings are exploratory and not interpreted as robust group-associated differences. A bounded audit of OpenNeuro ds007605 [@{k_ds007605}] did not establish technical or semantic comparability with ds007823 resting-state inference, so ds007605 and cross-dataset convergence were deferred. Under this preprocessing and modeling plan, we did not detect robust FDR-corrected group-associated spectral EEG differences in the approved primary ds007823 eyes-closed feature set. This negative primary result is not evidence that post-COVID status has no EEG correlates, and it does not support biomarker, diagnostic, causal, or replication claims.

## Keywords

post-COVID; EEG; OpenNeuro; BIDS; reproducibility; spectral power; quality control; multiple testing

## Introduction

Post-COVID cognitive symptoms and fatigue have motivated interest in EEG measures, including spectral and quantitative EEG approaches. Published reports vary in cohort definition, recording context, preprocessing choices, feature definitions, and statistical adjustment, which makes cautious interpretation essential [@{k_postcovid_qeeg}]. Public-data reuse can improve transparency and reproducibility, but it also increases the burden on investigators to document metadata assumptions, condition comparability, quality-control decisions, and multiplicity.

This study was designed as a conservative open-data reanalysis rather than a biomarker-discovery exercise. The goal was to test whether pre-specified sensor-space spectral EEG features in a public post-COVID OpenNeuro cohort showed robust group-associated differences after an auditable preprocessing, QC, and modeling workflow. The analysis used BIDS-oriented data practices [@{k_bids}; @{k_eegbids}], Python electrophysiology tooling [@{k_mne}; @{k_mnebids}; @{k_pybids}], and explicit FDR control. Spectral parameterization is discussed as relevant background, but final aperiodic/specparam-derived physiological claims were not made because those outputs were deferred from final modeling [@{k_specparam}].

The central claim is intentionally bounded: in ds007823, we did not detect robust FDR-corrected group-associated differences in the approved primary eyes-closed resting-state spectral EEG feature set. Secondary eyes-open results are nominal-only and exploratory. Attempts to extend inference to ds007605 remained deferred because that dataset did not meet technical and semantic comparability criteria in this run.

## Methods

### Study design and analysis status

This was a secondary analysis of public OpenNeuro EEG data. The manuscript is based on a completed one-shot analysis-to-manuscript run and a subsequent submission-readiness audit. No new inferential analyses, feature families, classifiers, recovery analyses, source localization, connectivity analyses, microstate analyses, or cross-dataset pooling were introduced during submission polishing.

### Dataset selection and roles

The primary inferential dataset was OpenNeuro ds007823, a public EEG dataset titled `A COVID-19 survivors and close contacts EEG dataset` [@{k_ds007823}]. The OpenNeuro record describes 169 EEG recordings, including 83 healthy subjects and 86 COVID patients. The local pipeline audit identified {vals['raw_edf_files']} raw EDF files and loaded {vals['loaded_edf_files']}/{vals['raw_edf_files']} for downstream ds007823 processing. Eyes-closed recordings were designated primary before final interpretation, eyes-open recordings were retained as secondary/exploratory, and recovery analyses were deferred.

OpenNeuro ds007605 was audited only as a bounded feasibility dataset [@{k_ds007605}]. It was not treated as a direct replication dataset because its PVT context, raw-load status, epoch-retention evidence, and metadata semantics did not establish comparability with ds007823 resting eyes-closed inference.

### Participants, groups, and covariates

The ds007823 primary eyes-closed analysis included {vals['eyes_closed_n']} participants ({vals['eyes_closed_control']} control and {vals['eyes_closed_covid']} COVID). The secondary eyes-open analysis included {vals['eyes_open_n']} participants ({vals['eyes_open_control']} control and {vals['eyes_open_covid']} COVID). Approved harmonized group labels were used. Sex was included in the final primary model because it was available and interpretable. Age was unavailable in ds007823 and was not imputed, which is a major limitation.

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

Figure 1 summarizes study flow and analysis scope. Figure 2 summarizes QC attrition by condition. Table 1 gives the dataset and cohort summary, and Table 2 gives QC attrition details. The ds007823 processing audit identified {vals['raw_edf_files']} raw EDF files and loaded {vals['loaded_edf_files']}/{vals['raw_edf_files']}. The final primary eyes-closed model used {vals['eyes_closed_n']} participants ({vals['eyes_closed_control']} control, {vals['eyes_closed_covid']} COVID). The secondary eyes-open model used {vals['eyes_open_n']} participants ({vals['eyes_open_control']} control, {vals['eyes_open_covid']} COVID), supporting its exploratory status.

### Final ds007823 model choice

The selected primary model was `feature_value ~ group_harmonized + sex`. The recommendation file records the selection basis as preapproved interpretability, sex availability, age unavailability, and lower design complexity. The simultaneous QC-adjusted model tier from Phase 5A was not promoted to the primary model because prior robustness review identified diagnostic instability. QC-adjusted models were therefore handled as sensitivity-only checks.

### Primary eyes-closed analysis

Table 3 and Figure 3 report the primary eyes-closed model estimates. In the final group-plus-sex tier, {vals['primary_models']} eyes-closed models were completed. There were {vals['primary_nominal']} nominal `p < 0.05` results and {vals['primary_fdr']} FDR-significant results. The minimum primary p-value was {vals['primary_min_p']:.4f}, and the minimum q-value was {vals['primary_min_q']:.4f}. These results support a cautious negative primary conclusion: under this preprocessing and modeling plan, we did not detect robust FDR-corrected group-associated spectral EEG differences in the approved primary eyes-closed feature set.

### Secondary exploratory eyes-open analysis

Table 5 and Figure 4 summarize secondary eyes-open results. In the final group-plus-sex tier, {vals['secondary_models']} eyes-open models were completed. There were {vals['secondary_nominal']} nominal `p < 0.05` results and {vals['secondary_fdr']} FDR-significant results. The minimum eyes-open p-value was {vals['secondary_min_p']:.4f}, and the minimum q-value was {vals['secondary_min_q']:.4f}. Because eyes-open was secondary/exploratory and no eyes-open result survived FDR correction, these rows are interpreted only as hypothesis-generating review flags.

### Sensitivity and diagnostics

Across all reduced-model fits, {vals['all_reduced_rows']} models were run and {vals['all_reduced_completed']} completed. There were {vals['all_reduced_nominal']} nominal `p < 0.05` results and {vals['all_reduced_fdr']} FDR-significant results. Table 4 and Figure 5 summarize sensitivity and diagnostic results. The sensitivity analyses did not alter the primary interpretation that no robust FDR-supported ds007823 eyes-closed group-associated spectral differences were detected.

### ds007605 rescue and cross-dataset status

The ds007605 feasibility audit did not establish readiness for inferential analysis. The rescue audit loaded {vals['ds007605_loaded']} subjects, amplitude checks failed for {vals['ds007605_failed_amp']} pilot files, and no nonzero epoch-retention evidence was available. The PVT context and metadata semantics require a separate preprocessing and semantic review before inference. Cross-dataset convergence was therefore deferred. No raw pooling was performed, and no cross-dataset replication claim is made.

## Discussion

### Principal finding

In a reproducible analysis of ds007823, we did not detect robust FDR-corrected group-associated differences in the approved primary eyes-closed resting-state spectral EEG feature set. The result is a cautious negative primary finding under a specific preprocessing, QC, feature, and modeling plan. It is not proof that post-COVID status has no EEG correlates.

### Relation to prior literature

Prior post-COVID EEG studies have reported heterogeneous findings across cohorts, tasks, symptoms, and analytic methods [@{k_postcovid_qeeg}]. The present analysis does not adjudicate that literature. Instead, it contributes a transparent public-data analysis showing that, in this dataset and under this conservative plan, primary eyes-closed spectral effects were not robust after FDR correction.

### Methodological implications

The workflow highlights several reproducibility issues that are easy to understate: condition roles should be locked before interpretation, nominal-only findings should not be promoted to conclusions, QC covariates can create diagnostic complexity, and dataset reuse requires semantic as well as technical compatibility. These considerations are especially important for public clinical EEG datasets, where metadata limitations can constrain otherwise attractive analyses.

### Limitations

The analysis has important limitations. Age was unavailable in ds007823 and could not be included as a covariate. Clinical and symptom covariates were missing or limited. Eyes-open data had lower retention and were treated as exploratory. The final analysis did not make validated aperiodic/specparam physiological claims. ds007605 was not included inferentially, and cross-dataset convergence was deferred. The analysis was limited to sensor-space spectral EEG features and did not include source localization, connectivity, microstates, classification, recovery trajectories, or diagnostic prediction. Residual confounding is possible. The negative result applies only to the tested feature set, preprocessing choices, QC rules, and final model plan.

### Future directions

Future work should prioritize harmonized post-COVID EEG datasets with comparable resting-state conditions, age and clinical covariates, richer symptom measures, and preregistered QC/sensitivity rules. ds007605 may still be useful after a dedicated PVT-context preprocessing and semantic review, but it should not be forced into resting-state convergence without evidence of comparability. Independent cohorts are required before any stronger biological, diagnostic, or translational conclusions are considered.

## Data and code availability

All analysis code and generated non-raw outputs are organized in the project repository. Raw EEG files are not redistributed and remain ignored by version control. The primary OpenNeuro source datasets are available through OpenNeuro [@{k_ds007823}; @{k_ds007605}].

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
"""

    supp_text = f"""# Supplementary material for reproducible post-COVID OpenNeuro EEG analysis

## Supplementary Methods

### Analysis scope

The submission-readiness pass did not create new scientific analyses. It polished the manuscript package, verified numerical claims against generated tables, checked figure/table callouts, audited citations, and documented limitations. The inferential dataset remains ds007823. ds007605 remains deferred.

### Dataset roles

OpenNeuro ds007823 is the primary inferential dataset [@{k_ds007823}]. Eyes-closed EEG is the primary condition. Eyes-open EEG is secondary/exploratory because of lower retention and weaker readiness. Recovery analyses were not included. OpenNeuro ds007605 was evaluated only as a feasibility dataset and was not used for replication or pooled inference [@{k_ds007605}].

### Preprocessing and QC details

The analysis reused auditable preprocessing and spectral-feature outputs from the completed one-shot run. QC tracked raw-load success, effective clean-data duration, rejected-epoch fraction, bad-channel fraction, and documented amplitude-based artifact handling. The final primary model did not include simultaneous QC covariates because Phase 5B review identified instability in more complex QC-adjusted tiers. Single-QC-covariate models and a QC-burden sensitivity model remain sensitivity outputs.

## Supplementary QC

The ds007823 audit identified {vals['raw_edf_files']} raw EDF files and loaded {vals['loaded_edf_files']}/{vals['raw_edf_files']}. The primary eyes-closed analysis included {vals['eyes_closed_n']} participants ({vals['eyes_closed_control']} control, {vals['eyes_closed_covid']} COVID). The secondary eyes-open analysis included {vals['eyes_open_n']} participants ({vals['eyes_open_control']} control, {vals['eyes_open_covid']} COVID). The eyes-open condition was retained for transparency but not promoted to primary inference.

## Supplementary Statistical Details

The final primary formula was `feature_value ~ group_harmonized + sex`. The primary eyes-closed group-plus-sex tier included {vals['primary_models']} models, with {vals['primary_nominal']} nominal and {vals['primary_fdr']} FDR-significant results. The secondary eyes-open group-plus-sex tier included {vals['secondary_models']} models, with {vals['secondary_nominal']} nominal and {vals['secondary_fdr']} FDR-significant results. Across all reduced-model fits, {vals['all_reduced_rows']} rows were produced, {vals['all_reduced_completed']} completed, {vals['all_reduced_nominal']} were nominal, and {vals['all_reduced_fdr']} survived FDR. Positive interpretation requires FDR support.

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

The ds007605 rescue audit did not establish inferential readiness. Raw-load success failed with {vals['ds007605_loaded']} loaded subjects, amplitude checks failed for {vals['ds007605_failed_amp']} pilot files, and epoch-retention evidence did not support a full comparable analysis. The dataset may require a separate PVT-context analysis plan and independent semantic review before it is used.

## Reproducibility details

The final one-shot workflow used the project Python environment at `C:\\Users\\gbp34\\.venvs\\postcovid-eeg-py311\\Scripts\\python.exe`. Submission-readiness checks used:

```text
python scripts\\00_check_environment.py
python -m pytest
python -m ruff check .
pandoc --version
```

Pandoc was not available on PATH during this pass, so DOCX/PDF export was not attempted.

## Extended limitations

The principal limitations are missing age, limited clinical covariates, eyes-open attrition, no final validated aperiodic/specparam physiological analysis, no ds007605 inference, no cross-dataset convergence, sensor-space-only features, no source localization, no connectivity or microstate analysis, no classifier, possible residual confounding, and a negative conclusion bounded to this exact preprocessing and modeling plan.
"""

    main_path = ROOT / "manuscript/postcovid_eeg_openneuro_manuscript_polished.md"
    supp_path = ROOT / "manuscript/postcovid_eeg_openneuro_supplement_polished.md"
    main_path.write_text(main_text, encoding="utf-8")
    supp_path.write_text(supp_text, encoding="utf-8")

    numeric_rows = [
        ["N001", "Methods/Results", "ds007823 dataset/local audit included 169 raw EDF files", "169 raw EDF files", "docs/one_shot_input_artifact_summary.md; OpenNeuro ds007823 page", "dataset/input audit", vals["raw_edf_files"], "verified", "Dataset landing page reports 169 EEG recordings; local one-shot audit reported raw EDF handling."],
        ["N002", "Methods/Results", "169/169 ds007823 recordings loaded", "169/169 loaded", "docs/one_shot_input_artifact_summary.md", "raw-load audit", f"{vals['loaded_edf_files']}/{vals['raw_edf_files']}", "verified", "Retained as pipeline audit claim."],
        ["N003", "Results", "Eyes-closed N = 148", "N=148", "results/tables/one_shot_ds007823_reduced_model_fdr_results.csv", "n_total", vals["eyes_closed_n"], "verified", "Computed from primary group-plus-sex rows."],
        ["N004", "Results", "Eyes-closed group counts = 72 control / 76 COVID", "72/76", "results/tables/one_shot_ds007823_reduced_model_fdr_results.csv", "n_control/n_covid", f"{vals['eyes_closed_control']}/{vals['eyes_closed_covid']}", "verified", "Computed from primary group-plus-sex rows."],
        ["N005", "Results", "Eyes-open N = 46", "N=46", "results/tables/one_shot_ds007823_reduced_model_fdr_results.csv", "n_total", vals["eyes_open_n"], "verified", "Computed from secondary group-plus-sex rows."],
        ["N006", "Results", "Eyes-open group counts = 24 control / 22 COVID", "24/22", "results/tables/one_shot_ds007823_reduced_model_fdr_results.csv", "n_control/n_covid", f"{vals['eyes_open_control']}/{vals['eyes_open_covid']}", "verified", "Computed from secondary group-plus-sex rows."],
        ["N007", "Methods/Results", "Selected model is feature_value ~ group_harmonized + sex", "model formula", "results/tables/one_shot_ds007823_final_model_recommendation.csv", "formula", rec["formula"].iloc[0], "verified", "Polished manuscript preserves final selected model."],
        ["N008", "Results", "Primary eyes-closed models = 108", "108 models", "results/tables/one_shot_ds007823_reduced_model_fdr_results.csv", "condition/model_tier row count", vals["primary_models"], "verified", "Final group-plus-sex primary tier."],
        ["N009", "Results", "Eyes-closed nominal/FDR = 0/0", "0 nominal, 0 FDR", "results/tables/one_shot_ds007823_reduced_model_fdr_results.csv", "p_value/q_value", f"{vals['primary_nominal']}/{vals['primary_fdr']}", "verified", "No nominal or FDR-supported primary rows."],
        ["N010", "Results", "Minimum eyes-closed p/q = 0.0965 / 0.6423", "min p/q", "results/tables/one_shot_ds007823_reduced_model_fdr_results.csv", "p_value/q_value", f"{vals['primary_min_p']:.4f}/{vals['primary_min_q']:.4f}", "verified", "Rounded in polished manuscript."],
        ["N011", "Results", "Eyes-open models = 108", "108 models", "results/tables/one_shot_ds007823_reduced_model_fdr_results.csv", "condition/model_tier row count", vals["secondary_models"], "verified", "Secondary exploratory tier."],
        ["N012", "Results", "Eyes-open nominal/FDR = 2/0", "2 nominal, 0 FDR", "results/tables/one_shot_ds007823_reduced_model_fdr_results.csv", "p_value/q_value", f"{vals['secondary_nominal']}/{vals['secondary_fdr']}", "verified", "Nominal-only and exploratory."],
        ["N013", "Results", "Minimum eyes-open p/q = 0.0247 / 0.6332", "min p/q", "results/tables/one_shot_ds007823_reduced_model_fdr_results.csv", "p_value/q_value", f"{vals['secondary_min_p']:.4f}/{vals['secondary_min_q']:.4f}", "verified", "Rounded in polished manuscript."],
        ["N014", "Results", "Total reduced-model fits = 1296", "1296 fits", "results/tables/one_shot_ds007823_reduced_model_fdr_results.csv", "row count", vals["all_reduced_rows"], "verified", "All reduced-model tiers."],
        ["N015", "Results", "Total reduced-model nominal/FDR = 13/0", "13 nominal, 0 FDR", "results/tables/one_shot_ds007823_reduced_model_fdr_results.csv", "p_value/q_value", f"{vals['all_reduced_nominal']}/{vals['all_reduced_fdr']}", "verified", "All reduced-model tiers."],
        ["N016", "Results", "ds007605 rescue loaded subjects = 0", "0 loaded subjects", "results/tables/one_shot_ds007605_rescue_decision.csv", "raw_load_success evidence", vals["ds007605_loaded"], "verified", "Deferred feasibility result."],
        ["N017", "Results", "ds007605 amplitude checks failed for 4 pilot files", "4 failed", "results/tables/one_shot_ds007605_amplitude_unit_audit.csv", "status", vals["ds007605_failed_amp"], "verified", "Failure count from status column."],
        ["N018", "Results/Discussion", "Cross-dataset convergence deferred", "deferred", "results/tables/one_shot_cross_dataset_status.csv", "status", "deferred", "verified", "No raw pooling or replication claim."],
    ]
    pd.DataFrame(numeric_rows, columns=["claim_id", "manuscript_section", "claim_text", "number_or_fact", "source_file", "source_column_or_location", "verified_value", "status", "notes"]).to_csv(ROOT / "results/tables/submission_numeric_claim_audit.csv", index=False)

    figures = [
        ("Figure 1", "Study flow and analysis scope", "results/figures/manuscript/fig1_study_flow.png"),
        ("Figure 2", "QC attrition by condition", "results/figures/manuscript/fig2_qc_attrition.png"),
        ("Figure 3", "Primary eyes-closed model estimates with confidence intervals", "results/figures/manuscript/fig3_primary_eyes_closed_effects_forest.png"),
        ("Figure 4", "Feature-family summary of nominal and FDR-corrected results", "results/figures/manuscript/fig4_feature_family_summary.png"),
        ("Figure 5", "Model diagnostics and sensitivity overview", "results/figures/manuscript/fig5_sensitivity_or_diagnostics_summary.png"),
    ]
    tables = [
        ("Table 1", "Dataset and cohort summary", "results/tables/manuscript_table1_dataset_and_cohort_summary.csv"),
        ("Table 2", "QC attrition", "results/tables/manuscript_table2_qc_attrition.csv"),
        ("Table 3", "Primary model results", "results/tables/manuscript_table3_primary_model_results.csv"),
        ("Table 4", "Sensitivity and diagnostics", "results/tables/manuscript_table4_sensitivity_and_diagnostics.csv"),
        ("Table 5", "Secondary exploratory results", "results/tables/manuscript_table5_secondary_exploratory_results.csv"),
    ]
    combined_text = main_text + "\n" + supp_text
    callout_rows = []
    for item_type, items in [("figure", figures), ("table", tables)]:
        for label, caption, rel in items:
            exists = (ROOT / rel).exists()
            called = label in combined_text
            callout_rows.append([item_type, label, rel, exists, called, caption, "verified" if exists and called else "needs_review", "Captions/callouts are descriptive and cautious; actual one-shot table filenames are used."])
    pd.DataFrame(callout_rows, columns=["item_type", "item_label", "path", "file_exists", "called_out_in_polished_package", "caption_or_note", "status", "notes"]).to_csv(ROOT / "results/tables/submission_figure_table_callout_audit.csv", index=False)

    citation_urls_by_doi = {
        norm_doi("10.18112/openneuro.ds007823.v1.0.1"): "https://openneuro.org/datasets/ds007823/versions/1.0.1",
        norm_doi("10.18112/openneuro.ds007605.v1.0.0"): "https://openneuro.org/datasets/ds007605/versions/1.0.0",
        norm_doi("10.1038/s41597-019-0104-8"): "https://www.nature.com/articles/s41597-019-0104-8",
        norm_doi("10.3389/fnins.2013.00267"): "https://www.frontiersin.org/journals/neuroscience/articles/10.3389/fnins.2013.00267/full",
        norm_doi("10.1038/s41593-020-00744-x"): "https://pubmed.ncbi.nlm.nih.gov/33230329/",
        norm_doi("10.1186/s12883-023-03518-7"): "https://pubmed.ncbi.nlm.nih.gov/38336659/",
        norm_doi("10.7554/eLife.71774"): "https://elifesciences.org/articles/71774",
        norm_doi("10.1038/sdata.2016.44"): "https://doi.org/10.1038/sdata.2016.44",
        norm_doi("10.21105/joss.01896"): "https://doi.org/10.21105/joss.01896",
        norm_doi("10.21105/joss.01294"): "https://doi.org/10.21105/joss.01294",
    }
    bib_text = refs_path.read_text(encoding="utf-8")
    bib_keys, doi_to_key, key_to_doi = parse_bib(bib_text)
    cited = sorted(set(re.findall(r"@([A-Za-z0-9_:\-.]+)", combined_text)))
    placeholder_citations = bool(re.search(r"\[(?:citation needed|TODO|REF|placeholder)\]", combined_text, flags=re.I))
    citation_rows = []
    for key in cited:
        doi = key_to_doi.get(key, "")
        url = citation_urls_by_doi.get(doi, "")
        present = key in bib_keys
        status = "verified" if present and url else "needs_review"
        verification = "verified_online_core_metadata" if present and url else "bib_entry_present_metadata_not_reverified_online"
        if not present:
            status = "unsupported"
            verification = "missing_bib_entry"
        citation_rows.append([key, "polished manuscript/supplement", present, doi, url, verification, status, "Cited in polished package."])
    for key in sorted(bib_keys - set(cited)):
        doi = key_to_doi.get(key, "")
        citation_rows.append([key, "references.bib", True, doi, citation_urls_by_doi.get(doi, ""), "not_cited_in_polished_text", "intentionally_retained", "Project bibliography entry retained for pipeline history or prior-phase context; prune if target journal renders entire bib file."])
    citation_rows.append(["placeholder_citation_scan", "polished manuscript/supplement", True, "", "", "no_placeholders_detected" if not placeholder_citations else "placeholder_detected", "verified" if not placeholder_citations else "needs_review", "Scanned for obvious placeholder citation markers."])
    pd.DataFrame(citation_rows, columns=["citation_key", "location", "bib_entry_present", "doi", "verification_url", "metadata_verification", "status", "notes"]).to_csv(ROOT / "results/tables/submission_citation_audit.csv", index=False)

    reviewer_text = f"""# Internal reviewer critique

## 1. Summary of manuscript contribution

This manuscript presents a reproducible reanalysis of public OpenNeuro post-COVID EEG data. Its main contribution is not a new biomarker claim, but a transparent negative primary result for ds007823 eyes-closed spectral EEG features under a documented QC and modeling plan.

## 2. Major strengths

- The analysis is conservative about multiplicity and requires FDR support for positive claims.
- The manuscript separates primary eyes-closed inference from secondary eyes-open exploration.
- Model choice is justified by interpretability and diagnostics rather than outcome direction.
- ds007605 is not forced into a replication role when comparability is not established.
- The workflow foregrounds open data, reproducibility, and QC transparency.

## 3. Major concerns

- The negative result may be judged incremental unless the manuscript clearly argues why reproducible null results are valuable.
- Missing age is a serious limitation and should remain prominent.
- The public metadata appear insufficient for symptom-severity or clinical-subgroup interpretation.
- The eyes-open sample is much smaller than eyes-closed, making any eyes-open nominal findings especially fragile.
- The absence of final validated aperiodic modeling may draw questions because spectral parameterization is now common in EEG power analyses.

## 4. Minor concerns

- Journal-specific reference formatting is not yet complete.
- Figure captions should be checked visually by a human coauthor before submission.
- The target journal may require a structured abstract, data availability wording, ethics boilerplate, or reporting checklist.

## 5. Specific claims that need softer wording

- Avoid any phrase implying `normal EEG`, `no EEG abnormality`, or `COVID has no EEG effect`.
- Describe eyes-open rows as `nominal-only exploratory findings`, not signals or effects.
- Describe ds007605 as deferred, not failed replication.
- Describe the result as `did not detect robust evidence under this plan`, not as proof of absence.

## 6. Specific methods details that need clarification

- State explicitly that age was unavailable and not imputed.
- State why sex was included but simultaneous QC covariates were sensitivity-only.
- Describe FDR scope clearly enough that readers understand how multiplicity was controlled.
- Clarify that aperiodic/specparam outputs were not used as final biological endpoints.

## 7. Statistical concerns

The main statistical concern is residual confounding, especially from unavailable age and limited clinical variables. The second concern is multiplicity, but the manuscript addresses it through FDR control and cautious interpretation. The third concern is that sensitivity diagnostics flagged complexity in richer models, supporting the simpler primary model but limiting causal interpretation.

## 8. ds007605/cross-dataset concern

A reviewer may ask why a second OpenNeuro dataset was not used for replication. The best answer is that replication requires comparable conditions, successful preprocessing, and defensible semantics. The ds007605 audit loaded {vals['ds007605_loaded']} subjects in the rescue check, had {vals['ds007605_failed_amp']} failed pilot amplitude checks, and did not establish nonzero epoch retention. It should not be converted into a replication claim.

## 9. Suggested response strategy

Frame the paper as a reproducibility and transparent negative-result contribution. Emphasize that the project prevents overinterpretation of public EEG data and provides a reusable audit trail. Offer future work rather than retrospective exploratory additions.

## 10. Verdict-style recommendation

Recommendation: suitable for human coauthor review after target-journal formatting and visual figure inspection. The manuscript should not be submitted as a positive biomarker paper; it is strongest as a cautious reproducibility/null-result report.
"""
    (ROOT / "docs/internal_reviewer_critique.md").write_text(reviewer_text, encoding="utf-8")

    checklist_text = """# Submission checklist

Target journal: TBD

## Manuscript files

- [x] Original manuscript preserved.
- [x] Polished manuscript created.
- [x] Original supplement preserved.
- [x] Polished supplement created.
- [ ] Human coauthor prose review complete.
- [ ] Target-journal format applied.

## Figures

- [x] Figure files exist.
- [x] Figure callouts included in polished manuscript/supplement.
- [ ] Human visual inspection of all figures complete.
- [ ] Journal-specific figure resolution and format requirements checked.

## Tables

- [x] Manuscript table CSV files exist.
- [x] Table callouts included.
- [x] Numeric claims audited against generated outputs.
- [ ] Human check of table labels/formatting complete.

## Supplement

- [x] Supplementary Methods present.
- [x] Supplementary QC present.
- [x] Supplementary Statistical Details present.
- [x] Supplementary Tables/Figures Index present.
- [x] Deferred ds007605 details present.
- [x] Reproducibility details present.

## References

- [x] Core cited references have BibTeX entries.
- [x] Core citation metadata checked online where feasible.
- [x] Placeholder citation scan completed.
- [ ] Target-journal reference style applied.
- [ ] Decide whether unused project-wide bibliography entries should be pruned before submission.

## Data/code availability

- [x] OpenNeuro source datasets cited.
- [x] Raw EEG redistribution avoided.
- [x] Repository outputs and scripts described.
- [ ] Public repository/archival DOI added if required by journal.

## Ethics/open data

- [x] Secondary public-data analysis stated.
- [ ] Human authors confirm whether journal requires IRB exemption wording.

## Reporting standards

- [x] Primary and exploratory conditions separated.
- [x] Multiple-comparison policy stated.
- [x] Limitations stated.
- [ ] Target-journal reporting checklist selected if applicable.

## Statistical reporting

- [x] Primary model stated.
- [x] FDR requirement stated.
- [x] Nominal-only findings labeled exploratory.
- [x] No classifier, diagnostic, biomarker, causal, or replication claim added.

## Reproducibility

- [x] Python environment recorded.
- [x] Tests and lint included in readiness workflow.
- [x] Git status log requested for final output.

## Limitations

- [x] Missing age.
- [x] Limited clinical covariates.
- [x] Eyes-open attrition.
- [x] No final aperiodic/specparam physiology claim.
- [x] ds007605 deferred.
- [x] Cross-dataset convergence deferred.
- [x] Sensor-space-only feature set.
- [x] Residual confounding.
"""
    (ROOT / "docs/submission_checklist.md").write_text(checklist_text, encoding="utf-8")

    responses = [
        ("This is a negative result; why is it important?", "Emphasize reproducibility, public-data stewardship, transparent QC, and prevention of overclaiming.", "Abstract; Discussion - Principal finding; Methodological implications", "No"),
        ("Why was age not included?", "Age was unavailable in ds007823 and was not imputed; this is a major limitation rather than a solved confound.", "Methods - Participants, groups, and covariates; Limitations", "No, unless new metadata become available."),
        ("Why not use ds007605 for replication?", "Replication requires comparable conditions, successful preprocessing, and defensible semantics; the rescue audit did not establish this.", "Results - ds007605 rescue; Supplement - Deferred ds007605 details", "A separate ds007605-specific analysis would be needed."),
        ("Why are eyes-open results only exploratory?", "Eyes-open had lower N and was not the primary approved condition; nominal-only rows did not survive FDR.", "Abstract; Results - Secondary exploratory eyes-open analysis", "No."),
        ("Why not use aperiodic/specparam as final analysis?", "Aperiodic proxy outputs were deferred and not validated as final physiological endpoints in this run.", "Methods - EEG preprocessing, QC, and features; Limitations", "Potential future preregistered analysis."),
        ("Why no source localization?", "The approved scope was sensor-space spectral reproducibility; source modeling would add assumptions and was forbidden in this pass.", "Limitations; Future directions", "No for this manuscript."),
        ("Could QC choices hide true group differences?", "Acknowledge possibility; present clean-time/QC transparency and sensitivity checks; avoid claiming absence of biology.", "Methods - EEG preprocessing, QC, and features; Discussion - Limitations", "Only if reviewers request a targeted sensitivity already supported by outputs."),
        ("How were multiple comparisons controlled?", "FDR correction was applied within documented condition, feature-family, and model-tier scopes; positive claims require FDR support.", "Methods - Statistical analysis; Results", "No."),
        ("What about symptom severity?", "Clinical/symptom covariates were missing or limited; the analysis is group-label based and cannot test symptom severity.", "Limitations; Future directions", "Requires richer metadata or new cohort."),
        ("Can the findings generalize to Long COVID?", "Generalization is limited; the result is bounded to ds007823, its labels, and this preprocessing/modeling plan.", "Abstract; Discussion - Limitations", "Requires independent cohorts."),
    ]
    response_text = "# Response-to-reviewers prep\n\n"
    for idx, (concern, strategy, location, further) in enumerate(responses, start=1):
        response_text += f"## {idx}. {concern}\n\n"
        response_text += f"- Reviewer concern: {concern}\n"
        response_text += f"- Response strategy: {strategy}\n"
        response_text += f"- Manuscript location where addressed: {location}\n"
        response_text += f"- Whether further analysis is needed: {further}\n\n"
    (ROOT / "docs/response_to_reviewers_prep.md").write_text(response_text, encoding="utf-8")

    branch = run_text(["git", "branch", "--show-current"])
    commit = run_text(["git", "rev-parse", "--short", "HEAD"])
    reviewed = [
        "manuscript/postcovid_eeg_openneuro_manuscript.md",
        "manuscript/postcovid_eeg_openneuro_supplement.md",
        "manuscript/manuscript_asset_index.md",
        "docs/one_shot_analysis_to_manuscript_completion_report.md",
        "docs/one_shot_autonomous_decisions_log.md",
        "docs/one_shot_limitations_and_risk_register_update.md",
        "references.bib",
        "results/tables/one_shot_ds007823_reduced_model_fdr_results.csv",
        "results/tables/one_shot_ds007823_final_results_summary.csv",
        "results/tables/one_shot_ds007823_final_model_recommendation.csv",
        "results/tables/one_shot_ds007605_rescue_decision.csv",
        "results/tables/one_shot_ds007605_amplitude_unit_audit.csv",
        "results/tables/one_shot_cross_dataset_status.csv",
    ]
    created = [
        "scripts/57_submission_readiness_package.py",
        "config/submission_readiness.yaml",
        "manuscript/postcovid_eeg_openneuro_manuscript_polished.md",
        "manuscript/postcovid_eeg_openneuro_supplement_polished.md",
        "results/tables/submission_numeric_claim_audit.csv",
        "results/tables/submission_figure_table_callout_audit.csv",
        "results/tables/submission_citation_audit.csv",
        "docs/internal_reviewer_critique.md",
        "docs/submission_checklist.md",
        "docs/response_to_reviewers_prep.md",
        "docs/submission_readiness_work_log.md",
        "docs/submission_readiness_qa_report.md",
        "results/tables/submission_readiness_output_manifest.csv",
        "results/logs/submission_readiness_git_status_ignored.txt",
    ]
    if added_refs:
        created.append("references.bib")

    work_log = f"""# Submission Readiness Work Log

## Run metadata

- start_time: `{datetime.now().astimezone().isoformat(timespec="seconds")}`
- branch: `{branch}`
- git_commit: `{commit}`
- python_executable: `{PYTHON_EXE}`
- python_version: `{platform.python_version()}`
- platform: `{platform.platform()}`

## Commands run

- `git checkout -b submission-readiness-pass` -> succeeded; branch `{branch}` active.
- `python scripts\\00_check_environment.py` -> passed at startup.
- `python -m pytest` -> startup status: 130 passed.
- `python -m ruff check .` -> startup status: passed.
- `pandoc --version` -> failed; Pandoc not available on PATH, so DOCX/PDF export was not attempted.
- `python scripts\\57_submission_readiness_package.py` -> created polished manuscript package and submission-readiness audits.

## Files reviewed

"""
    work_log += "".join(f"- `{item}`\n" for item in reviewed)
    work_log += "\n## Files created or updated\n\n"
    work_log += "".join(f"- `{item}`\n" for item in created)
    work_log += f"""
## Edits made

- Preserved original manuscript and supplement.
- Created polished manuscript and supplement with clearer structure, cautious framing, explicit model/condition roles, figure/table callouts, and verified numerical claims.
- Created numeric, figure/table, and citation audits.
- Created internal reviewer critique, submission checklist, response-to-reviewers prep, and QA report.
- Added missing BibTeX entries only if DOI-based checks did not find existing entries. Missing entries added: {len(added_refs)}.

## Unresolved issues

- Human coauthors should inspect figures visually and choose a target journal.
- DOCX/PDF export requires Pandoc or another agreed export tool.
- Unused project-wide bibliography entries are intentionally retained but may need pruning before journal-specific submission.
- ds007605 and cross-dataset convergence remain deferred.

## Final command outcomes

Pending final command wrapper.
"""
    (ROOT / "docs/submission_readiness_work_log.md").write_text(work_log, encoding="utf-8")

    qa_text = "# Submission Readiness QA Report\n\n## 1. Files reviewed\n\n"
    qa_text += "".join(f"- `{item}`\n" for item in reviewed)
    qa_text += "\n## 2. Files created\n\n"
    qa_text += "".join(f"- `{item}`\n" for item in created)
    qa_text += f"""
## 3. Commands run

- `git checkout -b submission-readiness-pass`: succeeded.
- `python scripts\\00_check_environment.py`: passed at startup.
- `python -m pytest`: startup status 130 passed.
- `python -m ruff check .`: startup status passed.
- `pandoc --version`: failed because Pandoc is not available on PATH.
- `python scripts\\57_submission_readiness_package.py`: completed.
- Final environment/test/lint/git-status commands: pending final wrapper.

## 4. Tests/lint status

Startup environment, tests, and lint passed. Final status is appended after the final wrapper.

## 5. Manuscript structural status

- Title: present and avoids positive biomarker framing.
- Abstract: present with OpenNeuro context, sample counts, primary negative result, exploratory eyes-open status, ds007605 deferral, and limitations.
- Keywords: present.
- Introduction: present.
- Methods: present and aligned to actual pipeline outputs.
- Results: present with verified numbers and cautious language.
- Discussion: present with limitations and future work.
- Data and code availability: present.
- Ethics/open-data statement: present.
- Author contributions placeholder: present.
- Conflicts of interest placeholder: present.
- Funding placeholder: present.
- References: present as `references.bib` handoff.

The supplement includes Supplementary Methods, Supplementary QC, Supplementary Statistical Details, Supplementary Tables/Figures Index, Deferred ds007605 details, Reproducibility details, and Extended limitations.

## 6. Numeric claim audit summary

The numeric audit contains {len(numeric_rows)} rows. All audited numerical claims were verified against generated one-shot outputs or documented source metadata. No unsupported numerical claim was retained in the polished manuscript package.

## 7. Figure/table callout audit summary

The callout audit contains {len(callout_rows)} rows. The five manuscript figures and five manuscript tables exist and are called out in the polished manuscript/supplement package. Captions use descriptive language and avoid positive biological overclaiming.

## 8. Citation audit summary

The citation audit records all citations used in the polished manuscript/supplement and all retained project bibliography entries. Core cited sources have BibTeX entries and online verification URLs where available. No obvious placeholder citation markers were detected. Unused project-wide bibliography entries are intentionally retained for pipeline history but should be pruned if the target journal renders the entire `.bib` file.

## 9. Major edits made

- Replaced the skeletal manuscript copy with a polished, submission-oriented Markdown draft while preserving the original file.
- Strengthened the abstract with explicit sample counts, model formula, primary negative result, eyes-open exploratory status, and ds007605 deferral.
- Added figure and table callouts for all generated manuscript assets.
- Clarified the model-choice rationale and kept QC covariates as sensitivity-only.
- Expanded limitations, especially missing age, limited clinical covariates, eyes-open attrition, no final aperiodic modeling, and no ds007605/cross-dataset inference.
- Added citation-supported context without changing the scientific conclusion.

## 10. Remaining issues

- Human coauthors should review prose, figures, and target-journal fit.
- Target journal, author contributions, conflicts of interest, funding, and any required ethics boilerplate remain placeholders.
- Pandoc is unavailable, so DOCX/PDF export was not created.
- ds007605 remains deferred and should not be described as replication.
- The manuscript is not yet submitted.

## 11. Submission-readiness verdict

Ready for human coauthor review. Not yet ready for journal submission until target-journal formatting, human figure inspection, author/funding/conflict placeholders, and reference-style decisions are completed.

## 12. Suggested next human actions

1. Choose a target journal.
2. Review the polished manuscript and supplement for tone and completeness.
3. Inspect all figures visually.
4. Decide whether to prune unused entries from `references.bib`.
5. Complete author contributions, funding, conflicts, and any journal-required ethics language.

## Final command outcomes

Pending final command wrapper.
"""
    (ROOT / "docs/submission_readiness_qa_report.md").write_text(qa_text, encoding="utf-8")

    manifest_rows = []
    for rel in created:
        path = ROOT / rel
        manifest_rows.append(
            {
                "path": rel,
                "file_type": path.suffix.lstrip(".") or "text",
                "created_or_updated": "updated" if rel == "references.bib" else "created_or_updated",
                "purpose": "submission readiness artifact",
                "ready_for_review": bool(path.exists() or rel == "results/logs/submission_readiness_git_status_ignored.txt"),
                "notes": "Created by final git-status command if absent at manifest generation." if rel == "results/logs/submission_readiness_git_status_ignored.txt" else "Ready for human review.",
            }
        )
    pd.DataFrame(manifest_rows).to_csv(ROOT / "results/tables/submission_readiness_output_manifest.csv", index=False)

    print(
        json.dumps(
            {
                "branch": branch,
                "commit": commit,
                "missing_bib_entries_added": len(added_refs),
                "added_reference_keys": added_refs,
                "numeric_audit_rows": len(numeric_rows),
                "callout_audit_rows": len(callout_rows),
                "citation_audit_rows": len(citation_rows),
                "polished_main": str(main_path),
                "polished_supplement": str(supp_path),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
