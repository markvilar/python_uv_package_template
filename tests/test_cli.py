"""Test module for the command-line interface."""

from pathlib import Path

import pytest
from click.testing import CliRunner

from libtemp.cli.entrypoint import cli


@pytest.fixture(autouse=True)
def isolated_environment(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Runs each test without a .env file or a log level set."""
    monkeypatch.delenv("LIBTEMP_LOG_LEVEL", raising=False)
    monkeypatch.chdir(tmp_path)


def test_greet() -> None:
    """Unit test for the greet command."""
    result = CliRunner().invoke(cli, ["examples", "greet", "world"])
    assert result.exit_code == 0
    assert result.output == "hello to world\n"


def test_sum_shows_detail_only_when_verbose() -> None:
    """Unit test for the sum command and the verbose option."""
    arguments = ["examples", "sum", "1", "2"]
    result = CliRunner().invoke(cli, arguments)
    assert result.exit_code == 0
    assert result.output.endswith("3.0\n")
    assert "added 2 values" in result.output
    assert "added 1.0" not in result.output

    result = CliRunner().invoke(cli, [*arguments, "--verbose"])
    assert "added 1.0" in result.output


def test_sum_reads_log_level(monkeypatch: pytest.MonkeyPatch) -> None:
    """Unit test for the log level of the environment."""
    monkeypatch.setenv("LIBTEMP_LOG_LEVEL", "ERROR")
    result = CliRunner().invoke(cli, ["examples", "sum", "1", "2"])
    assert "added 2 values" not in result.output

    monkeypatch.setenv("LIBTEMP_LOG_LEVEL", "LOUD")
    result = CliRunner().invoke(cli, ["examples", "sum", "1", "2"])
    assert result.exit_code == 1
    assert "LIBTEMP_LOG_LEVEL" in result.output
