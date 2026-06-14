"""Shared filesystem and small utility helpers."""

from __future__ import annotations

from pathlib import Path


def find_project_root(start: str | Path | None = None) -> Path:
    """Return the nearest parent containing the Phase 0 project markers."""

    current = Path(start or Path.cwd()).resolve()
    if current.is_file():
        current = current.parent

    for candidate in (current, *current.parents):
        if (candidate / "pyproject.toml").exists() and (candidate / "config").is_dir():
            return candidate

    raise FileNotFoundError(
        f"Could not find project root from {current}; expected pyproject.toml and config/."
    )


def as_posix_relative(path: str | Path, root: str | Path) -> str:
    """Return a stable POSIX-style relative path for reports and manifests."""

    return Path(path).resolve().relative_to(Path(root).resolve()).as_posix()


def ensure_parent(path: str | Path) -> Path:
    """Create a file's parent directory and return the path."""

    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    return output
