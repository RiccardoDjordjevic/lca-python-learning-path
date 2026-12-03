"""Lesson 6 - errors.py: our own exception types.

One base class (LCAError) lets main() catch "anything that is the user's
fault" in a single place, while real bugs (TypeError, AttributeError, ...)
still crash loudly with a full traceback, which is what you want for bugs.

    Exception
    └── LCAError                 <- catch this in main()
        ├── DataFileError        a file is missing / unreadable / not valid JSON
        ├── InvalidRecipeError   the JSON is valid but doesn't describe a product
        └── UnknownMaterialError the recipe names a material we have no factor for
"""


class LCAError(Exception):
    """Base class for every error a user can fix by changing their input."""


class DataFileError(LCAError):
    """A data or recipe file is missing, unreadable or malformed."""


class InvalidRecipeError(LCAError):
    """A recipe file is valid JSON but breaks the recipe rules."""


class UnknownMaterialError(LCAError):
    """A material has no emission factor."""

    def __init__(self, material: str, known: list[str]):
        # TODO: store `material` and `known` on self, then call super().__init__(message)
        #       with a message such as:
        #       "Unknown material 'x'. Run with --list to see the 29 known materials."
        super().__init__(f"Unknown material '{material}'")
