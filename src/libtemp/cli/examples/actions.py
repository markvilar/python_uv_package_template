"""Actions of the ``libtemp examples`` group, one function per command.

An action builds what the command needs, such as the reporter, calls into the
rest of the package, and prints the result. It knows nothing of the options.
"""

from collections.abc import Sequence

import click
from rich.console import Console

from libtemp.common import print_hello_to
from libtemp.math import add_all
from libtemp.ports import LogLevel
from libtemp.reporting import RichReporter


def greet(subject: str) -> None:
    """Prints a greeting to a subject."""
    print_hello_to(subject)


def sum_values(
    values: Sequence[float], min_level: LogLevel = LogLevel.INFO
) -> None:
    """
    Prints the sum of values to stdout. The progress and the log lines go to
    stderr, so that the result can be piped.

    Arguments
    ---------
    values: Values to sum.
    min_level: The lowest level of the log lines that are shown.
    """
    with RichReporter(Console(stderr=True), min_level) as reporter:
        total: float = add_all(values, reporter)
    click.echo(total)
