from pathlib import Path

import pytest

from postcovid_eeg.config import (
    ConfigError,
    dataset_configs,
    ensure_directories,
    load_project_config,
    load_yaml,
    resolve_project_path,
)


def test_load_yaml_requires_mapping(tmp_path: Path) -> None:
    path = tmp_path / "bad.yaml"
    path.write_text("- not\n- a\n- mapping\n", encoding="utf-8")

    with pytest.raises(ConfigError):
        load_yaml(path)


def test_project_configs_load() -> None:
    configs = load_project_config("config")

    assert {"datasets", "paths", "preprocessing", "features", "stats"} <= set(configs)
    assert {"ds007823", "ds007605"} <= set(dataset_configs(configs["datasets"]))


def test_resolve_project_path_returns_absolute_path() -> None:
    assert resolve_project_path("config/datasets.yaml").is_absolute()


def test_ensure_directories_creates_configured_paths(tmp_path: Path) -> None:
    ensure_directories(
        {"data_root": str(tmp_path / "data"), "logs_root": str(tmp_path / "results" / "logs")}
    )

    assert (tmp_path / "data").is_dir()
    assert (tmp_path / "results" / "logs").is_dir()
