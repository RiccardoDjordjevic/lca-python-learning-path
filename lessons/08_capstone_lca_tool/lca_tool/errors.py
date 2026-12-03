"""Every error the user can fix by changing their input derives from LCAError."""


class LCAError(Exception):
    """Base class for expected, user-fixable problems."""


class DataFileError(LCAError):
    """A data or recipe file is missing, unreadable or malformed."""


class InvalidRecipeError(LCAError):
    """A recipe is valid JSON but breaks the recipe rules."""


class UnknownFactorError(LCAError):
    """No emission factor exists for a material / transport mode."""

    def __init__(self, kind: str, name: str, known: list[str]):
        self.kind, self.name, self.known = kind, name, known
        super().__init__(f"Unknown {kind} '{name}'. Known {kind}s: {', '.join(known)}")
