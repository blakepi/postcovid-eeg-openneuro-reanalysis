# Phase 5A ds007823 Postapproval Checklist

## Status

Phase 5A is approved for ds007823-only postapproval first-pass inference after
`config/ds007823_modeling_lock.yaml` validates as `human_modeling_approved`.

## Required Gate

| Item | Status | Evidence |
| --- | --- | --- |
| ds007823 semantic lock is human-approved | required | `config/ds007823_semantic_lock.yaml` |
| ds007823 modeling lock is human-modeling-approved | required | `config/ds007823_modeling_lock.yaml` |
| Inference, p-values, effect sizes, confidence intervals, and FDR are explicitly enabled | required | `approval` and `permissions` sections |
| ds007605, cross-dataset, recovery, classifier, and aperiodic proxy permissions remain false | required | modeling-lock validation |

## Approved Scope

| Activity | Status |
| --- | --- |
| ds007823 eyes-closed group-association models | primary |
| ds007823 eyes-open group-association models | secondary/exploratory |
| Sex-adjusted and QC-adjusted sensitivity tiers | approved if design audit passes |
| Hedges' g, CIs, p-values, FDR q-values, diagnostics, and QC-safe figures | approved |

## Prohibited Scope

| Activity | Status |
| --- | --- |
| ds007605 processing or inference | prohibited |
| Cross-dataset convergence or replication claims | prohibited |
| Recovery analysis | prohibited |
| Classifiers, source localization, or ROC/diagnostic plots | prohibited |
| Aperiodic proxy modeling as final scientific features | prohibited |
| Biomarker, diagnostic, causal, or manuscript-level mechanistic claims | prohibited |
