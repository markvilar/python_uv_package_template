"""Module for math functions."""

from collections.abc import Sequence

from .ports import Reporter


def add(first: float, second: float):
    """Adds two floating point numbers."""
    return first + second


def multiply(first: float, second: float) -> float:
    """Multiplies two floating point numbers."""
    return first * second


def add_all(
    values: Sequence[float], reporter: Reporter = Reporter.silent()
) -> float:
    """
    Adds a sequence of floating point numbers.

    Arguments
    ---------
    values: Numbers to add.
    reporter: Reporter of the progress; shows nothing by default.

    Returns
    -------
    The sum, or 0.0 if there are no values.
    """
    total: float = 0.0
    with reporter.track_task("Adding values", total=len(values)) as task:
        for value in values:
            total = add(total, value)
            reporter.logger.debug(f"added {value}, total is {total}")
            reporter.update(task, advance=1)
    reporter.logger.info(f"added {len(values)} values")
    return total
