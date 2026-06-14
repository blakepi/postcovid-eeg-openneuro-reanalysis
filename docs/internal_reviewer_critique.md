# Internal reviewer critique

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

A reviewer may ask why a second OpenNeuro dataset was not used for replication. The best answer is that replication requires comparable conditions, successful preprocessing, and defensible semantics. The ds007605 audit loaded 0 subjects in the rescue check, had 4 failed pilot amplitude checks, and did not establish nonzero epoch retention. It should not be converted into a replication claim.

## 9. Suggested response strategy

Frame the paper as a reproducibility and transparent negative-result contribution. Emphasize that the project prevents overinterpretation of public EEG data and provides a reusable audit trail. Offer future work rather than retrospective exploratory additions.

## 10. Verdict-style recommendation

Recommendation: suitable for human coauthor review after target-journal formatting and visual figure inspection. The manuscript should not be submitted as a positive biomarker paper; it is strongest as a cautious reproducibility/null-result report.
