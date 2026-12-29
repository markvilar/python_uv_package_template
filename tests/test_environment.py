"""Test module for the environment package."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from libtemp.environment import (
    find_env_file,
    load_environment,
)

EXAMPLE_FILE = Path(__file__).parents[1] / ".env.example"


@pytest.fixture(autouse=True)
def isolated_environment(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Runs each test in an empty directory without the variables set."""
    for name in ("DATA_DIR", "CACHE_DIR", "OUTPUT_DIR", "LOG_LEVEL"):
        monkeypatch.delenv(f"LIBTEMP_{name}", raising=False)
    monkeypatch.chdir(tmp_path)


def test_defaults_without_env_file(tmp_path: Path) -> None:
    """Unit test for unset and empty variables."""
    env_file = tmp_path / ".env"
    env_file.write_text("LIBTEMP_DATA_DIR=\nUNRELATED=1\n")
    environment = load_environment(env_file)
    assert environment.directories.data is None
    assert environment.logging.level == "INFO"


def test_env_file_is_found_from_subdirectory(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Unit test for the upwards search and the path resolution."""
    absolute = tmp_path / "elsewhere" / "cache"
    (tmp_path / ".env").write_text(
        f"LIBTEMP_DATA_DIR=./data\nLIBTEMP_CACHE_DIR={absolute.as_posix()}\n"
    )
    subdirectory = tmp_path / "nested" / "directory"
    subdirectory.mkdir(parents=True)
    monkeypatch.chdir(subdirectory)

    assert find_env_file() == tmp_path / ".env"
    directories = load_environment().directories
    assert directories.data == tmp_path / "data"
    assert directories.cache == absolute


def test_process_environment_takes_precedence(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Unit test for the precedence of the process environment."""
    (tmp_path / ".env").write_text("LIBTEMP_LOG_LEVEL=DEBUG\n")
    assert load_environment().logging.level == "DEBUG"
    monkeypatch.setenv("LIBTEMP_LOG_LEVEL", "ERROR")
    assert load_environment().logging.level == "ERROR"


def test_missing_env_file_raises(tmp_path: Path) -> None:
    """Unit test for an explicit .env file that does not exist."""
    with pytest.raises(FileNotFoundError):
        load_environment(tmp_path / "missing.env")


def test_invalid_value_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    """Unit test for the validation of the values."""
    monkeypatch.setenv("LIBTEMP_LOG_LEVEL", "LOUD")
    with pytest.raises(ValidationError):
        load_environment()


def test_example_file_sets_every_directory() -> None:
    """Unit test that .env.example loads and documents the directories."""
    directories = load_environment(EXAMPLE_FILE).directories
    assert None not in directories.model_dump().values()
