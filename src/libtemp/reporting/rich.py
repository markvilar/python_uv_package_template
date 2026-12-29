"""The reporter of the CLI, a rich live display of its progress tasks, and its
logger, which writes through the console of the display."""

import itertools
from logging import (
    Logger as StandardLogger,
    getLogger,
)
from types import TracebackType
from typing import (
    Final,
    Self,
)

from rich.console import Console
from rich.logging import RichHandler
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    TaskID,
    TextColumn,
    TimeElapsedColumn,
)

from libtemp.ports import (
    Logger,
    LogLevel,
    ProgressTaskID,
    Reporter,
)


class RichLogger(Logger):
    """
    A logger that writes its lines through a rich console, with their time,
    level and the file and line of their caller.

    The lines are forwarded to a standard logger of its own, which filters them
    by level and writes them through a rich handler. The standard logger does
    not propagate, so its lines never reach the root logger, and the
    diagnostics of Python's logging never reach it.
    """

    def __init__(
        self, console: Console, min_level: LogLevel = LogLevel.INFO
    ) -> None:
        """
        Create a logger that writes the lines at or above a level to a console.

        Arguments
        ---------
        console: Console to write to; the console of a live display writes the
            lines above it.
        min_level: The lowest level of the lines that are written.
        """
        self._logger: StandardLogger = getLogger(
            f"{_LOGGER_NAME_PREFIX}.{next(_logger_ids)}"
        )
        self._logger.propagate = False
        self._logger.setLevel(min_level)
        self._logger.addHandler(
            RichHandler(console=console, markup=False, show_path=True)
        )

    def debug(self, message: str) -> None:
        """
        Write a line of detail, if the minimum level is DEBUG.

        Arguments
        ---------
        message: Text to write; markup such as ``[red]`` is shown as written.
        """
        # stacklevel=2 attributes the line to the caller, not to this method.
        self._logger.debug(message, stacklevel=2)

    def info(self, message: str) -> None:
        """
        Write a line of the normal course of a run, if the minimum level is
        INFO or lower.

        Arguments
        ---------
        message: Text to write; markup such as ``[red]`` is shown as written.
        """
        self._logger.info(message, stacklevel=2)

    def warning(self, message: str) -> None:
        """
        Write a line about something that went wrong.

        Arguments
        ---------
        message: Text to write; markup such as ``[red]`` is shown as written.
        """
        self._logger.warning(message, stacklevel=2)

    def error(self, message: str) -> None:
        """
        Write a line about a failure.

        Arguments
        ---------
        message: Text to write; markup such as ``[red]`` is shown as written.
        """
        self._logger.error(message, stacklevel=2)


class RichReporter(Reporter):
    """
    A reporter that shows its progress tasks on a rich live display,
    and logs above it.

    The reporter is a context manager: ``with reporter:`` starts the live
    display and stops it when the block exits, also on an exception. The code
    that owns the display, such as a CLI command, runs the work inside the
    block; the code that does the work only sees the port. Calls outside the block are
    allowed, as in rich: tasks added before the display starts show once it
    does, and the lines of its logger are written to the console at any time.

    Rich shows one live display at a time, so a process builds one reporter
    and passes it to everything it runs.
    """

    def __init__(
        self,
        console: Console | None = None,
        min_level: LogLevel = LogLevel.INFO,
    ) -> None:
        """
        Create a reporter whose live display and logger write to a console.

        Arguments
        ---------
        console: Console to write to; a new console on stdout if None.
        min_level: The lowest level of the log lines that are written.
        """
        self._console: Console = console if console is not None else Console()
        self._logger: RichLogger = RichLogger(self._console, min_level)
        self._progress: Progress = Progress(
            TextColumn(
                "{task.description}", style="progress.description", markup=False
            ),
            BarColumn(),
            MofNCompleteColumn(),
            TimeElapsedColumn(),
            console=self._console,
        )

    @property
    def console(self) -> Console:
        """The console that the live display and the log lines write to, for
        printing tables around a run."""
        return self._console

    def __enter__(self) -> Self:
        """Start the live display."""
        self._progress.start()
        return self

    def __exit__(
        self,
        exception_type: type[BaseException] | None,
        exception: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Stop the live display, and let an exception propagate."""
        self._progress.stop()

    @property
    def logger(self) -> RichLogger:
        """The logger of the reporter, which writes above the live display."""
        return self._logger

    def add_task(
        self, description: str, total: int | None = None
    ) -> ProgressTaskID:
        """
        Add a progress task at the end of the live display.

        Arguments
        ---------
        description: What the task does; markup is shown as written.
        total: Units of work in the task, or None for a pulsing bar.

        Returns
        -------
        The id of the task.
        """
        return self._progress.add_task(description, total=total)

    def update(
        self,
        task: ProgressTaskID,
        *,
        advance: int | None = None,
        completed: int | None = None,
        total: int | None = None,
        description: str | None = None,
    ) -> None:
        """
        Advance a progress task, or set its count, total or description.

        Arguments
        ---------
        task: Id of the task to update.
        advance: Units of work completed since the last update.
        completed: Units of work completed so far.
        total: Units of work in the task.
        description: What the task does.

        A field that is None is left as it is.
        """
        self._progress.update(
            TaskID(task),
            advance=advance,
            completed=completed,
            total=total,
            description=description,
        )

    def remove_task(self, task: ProgressTaskID) -> None:
        """
        Remove a progress task from the live display.

        Arguments
        ---------
        task: Id of the task to remove.
        """
        self._progress.remove_task(TaskID(task))


_LOGGER_NAME_PREFIX: Final[str] = "libtemp.reporting.rich"
"""The prefix of the names of the standard loggers of the rich loggers."""

_logger_ids: Final["itertools.count[int]"] = itertools.count()
"""The ids that give each rich logger a standard logger of its own."""
