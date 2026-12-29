"""Module for the top-level command group."""

import click

from .examples import examples_command_group


@click.group(name="libtemp")
def cli() -> None:
    """Template package commands."""


cli.add_command(examples_command_group)


if __name__ == "__main__":
    cli()
