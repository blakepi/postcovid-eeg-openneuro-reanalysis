# Phase 1 OpenNeuro Access Notes

- `openneuro-py download --help` confirms repeated `--include` and `--exclude` options, target directory control, tag selection, hash/size verification, retry count, and concurrency controls.
- A CLI attempt showed that unmatched include patterns fail the whole command.
- Phase 1 therefore used the installed OpenNeuro Python package to query dataset file metadata, filtered exact metadata-sidecar filenames locally, and downloaded only those exact URLs.
- Raw-like extensions were excluded before download and audited afterward.
- No raw-like files were present in the download manifests.
