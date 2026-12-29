"""The reporter that long-running code reports the progress of its work to.

The reporter follows the design of rich's ``Console`` and ``Progress``: it reports
lines of plain text through its logger, and keeps a flat, ordered list of
progress tasks that are added, updated and removed by id. The code that does the
work types against the protocol, so it does not know which display shows its
progress: a rich display in the CLI, or nothing.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import (
    Final,
    Protocol,
)

from .log import Logger

type ProgressTaskID = int
"""The id of a progress task, as returned by Reporter.add_task."""


class Reporter(Protocol):
    """
    Reports the progress of work as log lines and a flat, ordered list of
    progress tasks.

    A reporter is called from the thread that runs the work; it promises no
    thread safety. A reporter that subclasses the protocol inherits
    ``track_task``; a class that only matches the protocol implements it itself.
    """

    @property
    def logger(self) -> Logger:
        """The logger of the reporter's lines of text."""
        ...

    def add_task(
        self, description: str, total: int | None = None
    ) -> ProgressTaskID:
        """
        Add a progress task at the end of the list.

        Arguments
        ---------
        description: What the task does, e.g. "Summing values".
        total: Units of work in the task, or None if the total is not known yet.

        Returns
        -------
        The id of the task.
        """
        ...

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

        Raises
        ------
        KeyError
            If the reporter holds no task with this id: it was never added, or
            it was removed.
        """
        ...

    def remove_task(self, task: ProgressTaskID) -> None:
        """
        Remove a progress task from the list.

        Arguments
        ---------
        task: Id of the task to remove.

        Raises
        ------
        KeyError
            If the reporter holds no task with this id: it was never added, or
            it was removed.
        """
        ...

    @contextmanager
    def track_task(
        self,
        description: str,
        total: int | None = None,
    ) -> Iterator[ProgressTaskID]:
        """
        Add a progress task, yield its id, and remove the task when the block
        exits, also on an exception.

        Arguments
        ---------
        description: What the task does, e.g. "Summing values".
        total: Units of work in the task, or None if the total is not known yet.

        Returns
        -------
        A context manager that yields the id of the task.
        """
        task: ProgressTaskID = self.add_task(description, total)
        try:
            yield task
        finally:
            self.remove_task(task)

    @staticmethod
    def silent() -> "Reporter":
        """
        Return the reporter that shows nothing, the default reporter.

        Returns
        -------
        A shared reporter whose methods do nothing.
        """
        return _SILENT_REPORTER


class _SilentReporter(Reporter):
    """
    A reporter that shows nothing.

    It has no state, so a single instance, returned by
    ``Reporter.silent()``, is shared, and every task it adds gets the
    same id.
    """

    @property
    def logger(self) -> Logger:
        """The silent logger, which drops every line."""
        return Logger.silent()

    def add_task(
        self, description: str, total: int | None = None
    ) -> ProgressTaskID:
        """Return the id 0, and keep no task."""
        return 0

    def update(
        self,
        task: ProgressTaskID,
        *,
        advance: int | None = None,
        completed: int | None = None,
        total: int | None = None,
        description: str | None = None,
    ) -> None:
        """Ignore the update, whatever the id."""

    def remove_task(self, task: ProgressTaskID) -> None:
        """Ignore the removal, whatever the id."""


_SILENT_REPORTER: Final[_SilentReporter] = _SilentReporter()
