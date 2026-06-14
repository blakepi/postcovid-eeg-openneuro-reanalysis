# Response-to-reviewers prep

## 1. This is a negative result; why is it important?

- Reviewer concern: This is a negative result; why is it important?
- Response strategy: Emphasize reproducibility, public-data stewardship, transparent QC, and prevention of overclaiming.
- Manuscript location where addressed: Abstract; Discussion - Principal finding; Methodological implications
- Whether further analysis is needed: No

## 2. Why was age not included?

- Reviewer concern: Why was age not included?
- Response strategy: Age was unavailable in ds007823 and was not imputed; this is a major limitation rather than a solved confound.
- Manuscript location where addressed: Methods - Participants, groups, and covariates; Limitations
- Whether further analysis is needed: No, unless new metadata become available.

## 3. Why not use ds007605 for replication?

- Reviewer concern: Why not use ds007605 for replication?
- Response strategy: Replication requires comparable conditions, successful preprocessing, and defensible semantics; the rescue audit did not establish this.
- Manuscript location where addressed: Results - ds007605 rescue; Supplement - Deferred ds007605 details
- Whether further analysis is needed: A separate ds007605-specific analysis would be needed.

## 4. Why are eyes-open results only exploratory?

- Reviewer concern: Why are eyes-open results only exploratory?
- Response strategy: Eyes-open had lower N and was not the primary approved condition; nominal-only rows did not survive FDR.
- Manuscript location where addressed: Abstract; Results - Secondary exploratory eyes-open analysis
- Whether further analysis is needed: No.

## 5. Why not use aperiodic/specparam as final analysis?

- Reviewer concern: Why not use aperiodic/specparam as final analysis?
- Response strategy: Aperiodic proxy outputs were deferred and not validated as final physiological endpoints in this run.
- Manuscript location where addressed: Methods - EEG preprocessing, QC, and features; Limitations
- Whether further analysis is needed: Potential future preregistered analysis.

## 6. Why no source localization?

- Reviewer concern: Why no source localization?
- Response strategy: The approved scope was sensor-space spectral reproducibility; source modeling would add assumptions and was forbidden in this pass.
- Manuscript location where addressed: Limitations; Future directions
- Whether further analysis is needed: No for this manuscript.

## 7. Could QC choices hide true group differences?

- Reviewer concern: Could QC choices hide true group differences?
- Response strategy: Acknowledge possibility; present clean-time/QC transparency and sensitivity checks; avoid claiming absence of biology.
- Manuscript location where addressed: Methods - EEG preprocessing, QC, and features; Discussion - Limitations
- Whether further analysis is needed: Only if reviewers request a targeted sensitivity already supported by outputs.

## 8. How were multiple comparisons controlled?

- Reviewer concern: How were multiple comparisons controlled?
- Response strategy: FDR correction was applied within documented condition, feature-family, and model-tier scopes; positive claims require FDR support.
- Manuscript location where addressed: Methods - Statistical analysis; Results
- Whether further analysis is needed: No.

## 9. What about symptom severity?

- Reviewer concern: What about symptom severity?
- Response strategy: Clinical/symptom covariates were missing or limited; the analysis is group-label based and cannot test symptom severity.
- Manuscript location where addressed: Limitations; Future directions
- Whether further analysis is needed: Requires richer metadata or new cohort.

## 10. Can the findings generalize to Long COVID?

- Reviewer concern: Can the findings generalize to Long COVID?
- Response strategy: Generalization is limited; the result is bounded to ds007823, its labels, and this preprocessing/modeling plan.
- Manuscript location where addressed: Abstract; Discussion - Limitations
- Whether further analysis is needed: Requires independent cohorts.

## Release and data availability note

The public reviewer-facing package is archived at DOI `10.5281/zenodo.20692643` (https://doi.org/10.5281/zenodo.20692643). Raw OpenNeuro EEG data are not redistributed; reviewers should retrieve raw data directly from OpenNeuro accessions ds007823 and ds007605.
