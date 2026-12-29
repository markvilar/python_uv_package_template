"""Module for options shared by the commands.

At module level it imports only the standard library and click, so that
``--help`` stays fast.
"""

from collections.abc import Callable
from typing import (
    TYPE_CHECKING,
    Any,
)

import click

if TYPE_CHECKING:
    from libtemp.ports import LogLevel


def verbose_option[F: Callable[..., Any]](function: F) -> F:
    """
    Adds the ``--verbose`` option, passed to the command as ``verbose``.

    Turn the flag into the lowest level of the shown lines with
    ``resolve_log_level``.
    """
    decorator: Callable[[F], F] = click.option(
        "--verbose",
        "-v",
        is_flag=True,
        default=False,
        help="Show the log lines of detail; overrides LIBTEMP_LOG_LEVEL.",
    )
    return decorator(function)


def resolve_log_level(verbose: bool) -> "LogLevel":
    """
    Resolves the lowest level of the log lines that a command shows.

    Arguments
    ---------
    verbose: Whether the command was given ``--verbose``.

    Returns
    -------
    DEBUG if verbose, else the level set by LIBTEMP_LOG_LEVEL.

    Raises
    ------
    click.ClickException: If the environment has an invalid value.
    """
    from pydantic import ValidationError

    from libtemp.environment import load_environment
    from libtemp.ports import LogLevel

    if verbose:
        return LogLevel.DEBUG
    try:
        return LogLevel[load_environment().logging.level]
    except ValidationError as error:
        raise click.ClickException(str(error)) from error
