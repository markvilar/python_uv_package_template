# Python Package Template - UV

![build-ubuntu](https://github.com/markvilar/python_uv_package_template/actions/workflows/build-ubuntu.yml/badge.svg)
![build-windows](https://github.com/markvilar/python_uv_package_template/actions/workflows/build-windows.yml/badge.svg)
![build-macos](https://github.com/markvilar/python_uv_package_template/actions/workflows/build-macos.yml/badge.svg)

A template repository for single-package python projects, with integration of [the uv package manager](https://docs.astral.sh/uv/). The repository
holds one package, and is not a uv workspace.


### Getting started

#### Installing `uv`

```shell
# Install poetry
pip3 install --user uv
```

#### Building the project

```shell
# Build the project
uv build
```

#### Running scripts

```shell
uv run <script>
```

#### Invoking tools

```shell
# Invoke ruff check
uv run ruff check .

# Invoke ruff check and fix what it can, such as the sorting of imports
uv run ruff check --fix .

# Invoke ruff format
uv run ruff format .

# Invoke mypy
uv run mypy src/ tests/

# Invoke pytest, in parallel with pytest-xdist
uv run pytest

# Invoke pytest in a single process, e.g. for debugging
uv run pytest -n 0
```

#### Command-line interface

```shell
uv run libtemp --help
uv run libtemp examples greet world
uv run libtemp examples sum 1 2 3 --verbose
```

Each command group is a subpackage of `libtemp.cli`, added to the top-level group in
`cli/entrypoint.py`. `libtemp.cli.examples` shows the layout:

- `commands.py` declares the arguments, options and help texts, and calls one action per command.
- `actions.py` calls into the rest of the package and prints the result.

#### Progress and logging

Code that takes a while to run takes a `Reporter` from `libtemp.ports`, silent by default, and
reports its progress and log lines through it (see `add_all` in `libtemp.math`). The CLI passes in
a `RichReporter` from `libtemp.reporting`, so the rest of the package does not depend on `rich`.

#### Environment variables

Environment variables are declared as typed settings in `libtemp.environment`, using
[pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/), and
machine-specific values are kept in a `.env` file:

```shell
# Create a local .env file, which is ignored by git
cp .env.example .env
```

```python
from libtemp.environment import load_environment

environment = load_environment()
environment.directories.data
environment.logging.level
```

Conventions:

- Read variables only through `load_environment`, not `os.environ`. Call it in entrypoints and
  scripts, and pass the values on as arguments.
- Group related variables in a `BaseSettings` class, and compose the groups in `Environment`.
- Give each field an explicit `validation_alias` with the project prefix, e.g. `LIBTEMP_DATA_DIR`.
  Rename the prefix along with the package when using this template.
- Document every variable in `.env.example`. Never commit `.env`.
- The nearest `.env` file, from the working directory upwards, is used. Process environment
  variables take precedence over it, and relative paths are resolved against its directory.


### Other uses

#### Managing packages

```shell
# Add a new package to the project
uv add <package>

# Add a development tool, which is not installed with the package
uv add --dev <package>

# Remove a package from the project
uv remove <package>
```


### References

1) [https://docs.astral.sh/uv/getting-started/](https://docs.astral.sh/uv/getting-started/)
