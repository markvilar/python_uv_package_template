# Python Project Template - UV

![ci](https://github.com/markvilar/python_uv_template/actions/workflows/ubuntu.yml/badge.svg)

A template repository for python packages with integration of [the uv package manager](https://docs.astral.sh/uv/).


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

# Invoke ruff format
uv run ruff format .

# Invoke mypy
uv run mypy src/ tests/

# Invoke pytest, in parallel with pytest-xdist
uv run pytest

# Invoke pytest in a single process, e.g. for debugging
uv run pytest -n 0
```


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
