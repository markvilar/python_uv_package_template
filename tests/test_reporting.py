"""Test module for the reporter and logger ports and their rich versions."""

import io

import pytest
from rich.console import Console

from libtemp.math import add_all
from libtemp.ports import (
    LogLevel,
    Reporter,
)
from libtemp.reporting import RichReporter


def _build_reporter(min_level: LogLevel) -> tuple[RichReporter, io.StringIO]:
    stream = io.StringIO()
    return RichReporter(Console(file=stream, width=120), min_level), stream


def test_silent_reporter_shows_nothing(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Unit test for the default reporter."""
    assert add_all([1.0, 2.0]) == 3.0
    captured = capsys.readouterr()
    assert captured.out == captured.err == ""
    assert Reporter.silent() is Reporter.silent()


def test_rich_logger_filters_by_level() -> None:
    """Unit test for the minimum level, and for markup shown as written."""
    reporter, stream = _build_reporter(LogLevel.WARNING)
    reporter.logger.debug("debug line")
    reporter.logger.info("info line")
    reporter.logger.warning("[red]warning line")
    reporter.logger.error("error line")
    output = stream.getvalue()
    assert "debug line" not in output
    assert "info line" not in output
    assert "[red]warning line" in output
    assert "error line" in output
    # The lines are attributed to the caller, not to the logger.
    assert "test_reporting.py" in output


def test_track_task_removes_task_on_exception() -> None:
    """Unit test for the removal of a task when its block fails."""
    reporter, _ = _build_reporter(LogLevel.INFO)
    with pytest.raises(ValueError):
        with reporter.track_task("Failing", total=1) as task:
            raise ValueError
    with pytest.raises(KeyError):
        reporter.update(task, advance=1)
