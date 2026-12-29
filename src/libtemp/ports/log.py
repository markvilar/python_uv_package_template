"""The logger that long-running code reports lines of text to.

The level of a line is given by the method called: ``debug``, ``info``,
``warning`` or ``error``. Which lines are shown is set by whoever builds the logger, with a
minimum level; the code that does the work only writes lines. The lines are the status
of a run for the person running it, kept apart from the diagnostics of Python's
``logging``.
"""

import logging
from enum import IntEnum
from typing import (
    Final,
    Protocol,
)


class LogLevel(IntEnum):
    """The level of a log line, with the values of Python's logging levels."""

    DEBUG = logging.DEBUG
    INFO = logging.INFO
    WARNING = logging.WARNING
    ERROR = logging.ERROR


class Logger(Protocol):
    """
    Reports lines of plain text, at the level of the method called.

    A logger is called from the thread that runs the work; it promises no
    thread safety. A message is shown as written, without markup.
    """

    def debug(self, message: str) -> None:
        """
        Report a line of detail, shown only when debugging.

        Arguments
        ---------
        message: Text to report.
        """
        ...

    def info(self, message: str) -> None:
        """
        Report a line of the normal course of a run.

        Arguments
        ---------
        message: Text to report.
        """
        ...

    def warning(self, message: str) -> None:
        """
        Report a line about something that went wrong but did not stop the run.

        Arguments
        ---------
        message: Text to report.
        """
        ...

    def error(self, message: str) -> None:
        """
        Report a line about a failure.

        Arguments
        ---------
        message: Text to report.
        """
        ...

    @staticmethod
    def silent() -> "Logger":
        """
        Return the logger that drops every line, the default logger.

        Returns
        -------
        A shared logger whose methods do nothing.
        """
        return _SILENT_LOGGER


class _SilentLogger(Logger):
    """
    A logger that drops every line.

    It has no state, so a single instance, returned by ``Logger.silent()``, is
    shared.
    """

    def debug(self, message: str) -> None:
        """Drop the message."""

    def info(self, message: str) -> None:
        """Drop the message."""

    def warning(self, message: str) -> None:
        """Drop the message."""

    def error(self, message: str) -> None:
        """Drop the message."""


_SILENT_LOGGER: Final[_SilentLogger] = _SilentLogger()
