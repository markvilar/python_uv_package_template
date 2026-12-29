"""Module for finding the .env file and resolving paths against it."""

from pathlib import Path
from typing import Final

ENV_FILE_NAME: Final = ".env"


def find_env_file(env_file: Path | None = None) -> Path | None:
    """
    Finds the .env file that the settings are read from.

    Arguments
    ---------
    env_file: The .env file to use. When None, the nearest .env file in the
        current working directory or its parents.

    Returns
    -------
    The .env file, or None if env_file is None and no .env file is found.

    Raises
    ------
    FileNotFoundError: If env_file is given and does not exist.
    """
    if env_file is not None:
        if not env_file.is_file():
            raise FileNotFoundError(
                f"the .env file {str(env_file)!r} does not exist"
            )
        return env_file.resolve()
    directory: Path = Path.cwd()
    for candidate in (directory, *directory.parents):
        path: Path = candidate / ENV_FILE_NAME
        if path.is_file():
            return path
    return None


def env_base_directory(env_file: Path | None) -> Path:
    """Returns the directory that relative paths are resolved against: the
    directory of the .env file, or the working directory if there is none."""
    return env_file.parent if env_file is not None else Path.cwd()


def resolve_env_path(path: Path | None, base: Path) -> Path | None:
    """Joins a relative path to the base directory. Absolute paths and None are
    returned as they are."""
    if path is None or path.is_absolute():
        return path
    return base / path
