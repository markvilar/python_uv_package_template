"""Click commands of the ``libtemp examples`` group.

This module holds only the interface: names, arguments, options and help texts.
Each command calls one function in ``actions``, which is imported when the
command runs, so that ``--help`` stays fast.
"""

import click

from libtemp.cli.options import (
    resolve_log_level,
    verbose_option,
)


@click.group(name="examples")
def examples_command_group() -> None:
    """Example commands."""


@examples_command_group.command("greet")
@click.argument("subject")
def greet_command(subject: str) -> None:
    """Print a greeting to SUBJECT."""
    from . import actions

    actions.greet(subject)


@examples_command_group.command("sum")
@click.argument("values", type=float, nargs=-1, required=True)
@verbose_option
def sum_command(values: tuple[float, ...], verbose: bool) -> None:
    """Print the sum of VALUES, and show the progress."""
    from . import actions

    actions.sum_values(values, min_level=resolve_log_level(verbose))
