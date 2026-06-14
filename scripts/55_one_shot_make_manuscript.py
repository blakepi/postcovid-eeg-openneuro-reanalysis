"""Create manuscript, supplement, literature log, and references."""

# ruff: noqa: E501,I001

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from postcovid_eeg.config import resolve_project_path  # noqa: E402
from postcovid_eeg.one_shot_manuscript import manuscript_text, supplement_text  # noqa: E402
from postcovid_eeg.one_shot_reporting import markdown_table, write_markdown  # noqa: E402

REFERENCES = r"""
@misc{OpenNeuroDS007823,
  title = {A COVID-19 survivors and close contacts EEG dataset},
  year = {2026},
  howpublished = {OpenNeuro ds007823 version 1.0.1},
  doi = {10.18112/openneuro.ds007823.v1.0.1},
  url = {https://openneuro.org/datasets/ds007823/versions/1.0.1}
}

@misc{OpenNeuroDS007605,
  title = {EPOC},
  year = {2026},
  howpublished = {OpenNeuro ds007605 version 1.0.0},
  url = {https://openneuro.org/datasets/ds007605/versions/1.0.0}
}

@article{Pernet2019EEGBIDS,
  title = {EEG-BIDS, an extension to the brain imaging data structure for electroencephalography},
  author = {Pernet, Cyril R. and Appelhoff, Stefan and Gorgolewski, Krzysztof J. and Flandin, Guillaume and Phillips, Christophe and Delorme, Arnaud and Oostenveld, Robert},
  journal = {Scientific Data},
  volume = {6},
  pages = {103},
  year = {2019},
  doi = {10.1038/s41597-019-0104-8}
}

@article{Gramfort2013MNE,
  title = {MEG and EEG data analysis with MNE-Python},
  author = {Gramfort, Alexandre and Luessi, Martin and Larson, Eric and Engemann, Denis A. and Strohmeier, Daniel and Brodbeck, Christian and Goj, Roman and Jas, Mainak and Brooks, Teon and Parkkonen, Lauri and Hämäläinen, Matti},
  journal = {Frontiers in Neuroscience},
  volume = {7},
  pages = {267},
  year = {2013},
  doi = {10.3389/fnins.2013.00267}
}

@article{Donoghue2020Specparam,
  title = {Parameterizing neural power spectra into periodic and aperiodic components},
  author = {Donoghue, Thomas and Haller, Matar and Peterson, Erik J. and Varma, Paroma and Sebastian, Priyadarshini and Gao, Richard and Noto, Torben and Lara, Antonio H. and Wallis, Jonathan D. and Knight, Robert T. and Shestyuk, Avgusta and Voytek, Bradley},
  journal = {Nature Neuroscience},
  volume = {23},
  pages = {1655--1665},
  year = {2020},
  doi = {10.1038/s41593-020-00744-x}
}

@article{PostCOVIDQEEG2023,
  title = {Cognitive function and quantitative electroencephalogram analysis in COVID-19 survivors with cognitive complaints},
  journal = {BMC Neurology},
  year = {2023},
  doi = {10.1186/s12883-023-03518-7},
  url = {https://link.springer.com/article/10.1186/s12883-023-03518-7}
}
"""


def _append_references() -> None:
    path = resolve_project_path("references.bib")
    existing = path.read_text(encoding="utf-8") if path.exists() else ""
    additions = []
    for block in REFERENCES.strip().split("\n\n"):
        key = block.split("{", 1)[1].split(",", 1)[0]
        if key not in existing:
            additions.append(block)
    if additions:
        path.write_text(existing.rstrip() + "\n\n" + "\n\n".join(additions) + "\n", encoding="utf-8")


def main() -> int:
    summary = pd.read_csv(resolve_project_path("results/tables/one_shot_ds007823_final_results_summary.csv"))
    ds_decision = pd.read_csv(resolve_project_path("results/tables/one_shot_ds007605_rescue_decision.csv"))
    ds_outcome = "deferred pending separate PVT-context preprocessing and semantic review"
    cross_outcome = "deferred because ds007605 was not defensibly comparable in this run"
    manuscript = manuscript_text(summary, ds_outcome, cross_outcome)
    supplement = supplement_text()
    manuscript_path = resolve_project_path("manuscript/postcovid_eeg_openneuro_manuscript.md")
    supplement_path = resolve_project_path("manuscript/postcovid_eeg_openneuro_supplement.md")
    manuscript_path.parent.mkdir(parents=True, exist_ok=True)
    manuscript_path.write_text(manuscript, encoding="utf-8")
    supplement_path.write_text(supplement, encoding="utf-8")
    assets = pd.DataFrame(
        [
            {"asset": "main_manuscript", "path": str(manuscript_path), "notes": "Markdown manuscript draft."},
            {"asset": "supplement", "path": str(supplement_path), "notes": "Markdown supplement draft."},
            {"asset": "ds007605_decision", "path": "results/tables/one_shot_ds007605_rescue_decision.csv", "notes": markdown_table(ds_decision)},
        ]
    )
    resolve_project_path("manuscript/manuscript_asset_index.md").write_text("# Manuscript Asset Index\n\n" + markdown_table(assets, 20) + "\n", encoding="utf-8")
    _append_references()
    write_markdown(
        resolve_project_path("docs/one_shot_literature_update.md"),
        "One-Shot Literature Update",
        [
            "## Citation policy",
            "Only verified dataset/software/method references and directly checked post-COVID EEG/QEEG references were added. Citation verification should be revisited before journal submission.",
            "## Topics covered",
            "- OpenNeuro ds007823 and ds007605 dataset records\n- EEG-BIDS\n- MNE-Python\n- Spectral parameterization limitations\n- Post-COVID QEEG context",
        ],
    )
    write_markdown(
        resolve_project_path("docs/literature_search_log.md"),
        "Literature Search Log",
        [
            "## Sources checked",
            "- OpenNeuro ds007823 version 1.0.1\n- OpenNeuro ds007605 version 1.0.0\n- Pernet et al. 2019 EEG-BIDS DOI 10.1038/s41597-019-0104-8\n- Gramfort et al. 2013 MNE-Python DOI 10.3389/fnins.2013.00267\n- Donoghue et al. 2020 spectral parameterization DOI 10.1038/s41593-020-00744-x\n- BMC Neurology post-COVID QEEG DOI 10.1186/s12883-023-03518-7",
            "## Pending",
            "A full journal-submission reference audit should verify author lists and add any additional clinical background citations required by the target journal.",
        ],
    )
    print("One-shot manuscript and literature files generated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
