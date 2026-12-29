"""Module for the settings, read from the environment variables and .env file.

Each group of related variables is a BaseSettings class, and the groups are
composed into Environment. To add a variable, add a field with an explicit
validation alias to a group, and document it in .env.example.
"""

from pathlib import Path
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
)
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)

from .envfile import (
    ENV_FILE_NAME,
    env_base_directory,
    find_env_file,
    resolve_env_path,
)

type LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR"]


class EnvironmentDirectories(BaseSettings):
    """
    Directories of the project.

    Attributes
    ----------
    data: Directory that input data is read from (LIBTEMP_DATA_DIR).
    cache: Directory for disposable, intermediate files (LIBTEMP_CACHE_DIR).
    output: Directory that results are written to (LIBTEMP_OUTPUT_DIR).
    """

    model_config = SettingsConfigDict(
        env_file=ENV_FILE_NAME, extra="ignore", env_ignore_empty=True
    )

    data: Path | None = Field(default=None, validation_alias="LIBTEMP_DATA_DIR")
    cache: Path | None = Field(
        default=None, validation_alias="LIBTEMP_CACHE_DIR"
    )
    output: Path | None = Field(
        default=None, validation_alias="LIBTEMP_OUTPUT_DIR"
    )


class EnvironmentLogging(BaseSettings):
    """
    Logging settings of the project.

    Attributes
    ----------
    level: Lowest level of the messages to log (LIBTEMP_LOG_LEVEL).
    """

    model_config = SettingsConfigDict(
        env_file=ENV_FILE_NAME, extra="ignore", env_ignore_empty=True
    )

    level: LogLevel = Field(
        default="INFO", validation_alias="LIBTEMP_LOG_LEVEL"
    )


class Environment(BaseModel):
    """
    Composition of the settings groups. Create it with load_environment.

    Attributes
    ----------
    directories: Directories of the project.
    logging: Logging settings of the project.
    """

    directories: EnvironmentDirectories
    logging: EnvironmentLogging


def load_environment(env_file: Path | None = None) -> Environment:
    """
    Loads the environment. Process environment variables take precedence over
    the entries of the .env file.

    Arguments
    ---------
    env_file: The .env file to read. When None, the nearest .env file in the
        current working directory or its parents, if there is one.

    Returns
    -------
    The environment, with relative paths resolved against the directory of the
    .env file, or the current working directory if there is none.

    Raises
    ------
    FileNotFoundError: If env_file is given and does not exist.
    pydantic.ValidationError: If a variable has an invalid value.
    """
    found: Path | None = find_env_file(env_file)
    return Environment(
        directories=_load_directories(found),
        logging=EnvironmentLogging(_env_file=found),
    )


def _load_directories(env_file: Path | None) -> EnvironmentDirectories:
    base: Path = env_base_directory(env_file)
    directories = EnvironmentDirectories(_env_file=env_file)
    return directories.model_copy(
        update={
            "data": resolve_env_path(directories.data, base),
            "cache": resolve_env_path(directories.cache, base),
            "output": resolve_env_path(directories.output, base),
        }
    )
