"""The command-line interface of the package.

``entrypoint.cli`` is the top-level command group; each subpackage holds one
command group. Within a group, ``commands`` declares and parses the options and
calls one function in ``actions`` per command, and ``actions`` calls into the
rest of the package. Nothing outside this package imports from it.
"""
