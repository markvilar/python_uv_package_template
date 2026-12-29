"""Template package."""

from .common import (
    print_hello_from,
    print_hello_to,
)
from .math import (
    add,
    multiply,
)

__all__ = [
    "add",
    "multiply",
    "print_hello_from",
    "print_hello_to",
]
