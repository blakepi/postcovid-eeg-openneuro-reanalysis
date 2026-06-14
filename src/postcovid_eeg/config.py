"""Configuration loading helpers with fail-loud validation."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import yaml

from postcovid_eeg.utils import find_project_root

REQUIRED_CONFIG_FILES = (
    "datasets.yaml",
    "preprocessing.yaml",
    "features.yaml",
    "stats.yaml",
    "paths.yaml",
)


class ConfigError(RuntimeError):
    """Raised when a configuration file is missing or malformed."""


def load_yaml(path: str | Path) -> dict[str, Any]:
    """Load a YAML mapping from disk."""

    config_path = Path(path)
    if not config_path.exists():
        raise ConfigError(f"Configuration file does not exist: {config_path}")

    with config_path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)

    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ConfigError(f"Configuration file must contain a mapping: {config_path}")
    return data


def load_project_config(config_dir: str | Path = "config") -> dict[str, dict[str, Any]]:
    """Load all required Phase 0 configuration files."""

    directory = resolve_project_path(config_dir)
    if not directory.exists():
        raise ConfigError(f"Config directory does not exist: {directory}")

    missing = [name for name in REQUIRED_CONFIG_FILES if not (directory / name).exists()]
    if missing:
        raise ConfigError(f"Missing required config files in {directory}: {', '.join(missing)}")

    return {Path(name).stem: load_yaml(directory / name) for name in REQUIRED_CONFIG_FILES}


def resolve_project_path(path: str | Path) -> Path:
    """Resolve a project-relative path against the nearest project root."""

    candidate = Path(path)
    if candidate.is_absolute():
        return candidate
    return find_project_root() / candidate


def _iter_path_values(value: Any) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for child in value.values():
            yield from _iter_path_values(child)


def ensure_directories(paths_config: dict[str, Any]) -> None:
    """Create directories listed in paths.yaml."""

    for value in sorted(set(_iter_path_values(paths_config))):
        path = resolve_project_path(value)
        if path.suffix:
            path.parent.mkdir(parents=True, exist_ok=True)
        else:
            path.mkdir(parents=True, exist_ok=True)


def require_keys(
    mapping: dict[str, Any], required: list[str] | tuple[str, ...], context: str
) -> None:
    """Raise ConfigError when required keys are absent."""

    missing = [key for key in required if key not in mapping]
    if missing:
        raise ConfigError(f"Missing required keys in {context}: {', '.join(missing)}")


def dataset_configs(config: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Return dataset entries keyed by accession."""

    datasets = {key: value for key, value in config.items() if key.startswith("ds")}
    if "datasets" in config and isinstance(config["datasets"], dict):
        datasets.update(config["datasets"])
    if not datasets:
        raise ConfigError("datasets.yaml must define at least one dataset accession.")

    for key, value in datasets.items():
        if not isinstance(value, dict):
            raise ConfigError(f"Dataset entry must be a mapping: {key}")
        require_keys(value, ("accession", "local_metadata_dir", "local_raw_dir"), f"dataset {key}")
    return datasets


def load_config(name: str, config_dir: str | Path = "config") -> dict[str, Any]:
    """Compatibility wrapper for loading one named config file."""

    filename = name if name.endswith((".yaml", ".yml")) else f"{name}.yaml"
    return load_yaml(resolve_project_path(config_dir) / filename)


def load_project_configs(config_dir: str | Path = "config") -> dict[str, dict[str, Any]]:
    """Compatibility wrapper for older script names."""

    return load_project_config(config_dir)
