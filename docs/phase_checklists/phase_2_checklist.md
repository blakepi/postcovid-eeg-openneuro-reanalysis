# Phase 2 Checklist

- [x] Review Phase 1 metadata and harmonization audits.
- [x] Confirm raw EEG access plan and storage constraints.
- [x] Implement BIDS-aware raw EEG loading without group comparisons.
- [x] Verify sampling rates, references, channel types, annotations/events, and recording durations.
- [x] Implement conservative pilot preprocessing from config.
- [x] Generate QC tables with clean data seconds, retained epochs, rejected fraction, and warnings.
- [x] Produce raw reading, channel, event, QC, and feature smoke-test audit tables.
- [x] Stop scale-up where assumptions remain unresolved.
- [x] Do not compute final feature tables or inferential statistics in this phase.

Outcome: ds007823 is conditionally ready for pilot expansion; ds007605 needs QC threshold/unit review before scaling.
