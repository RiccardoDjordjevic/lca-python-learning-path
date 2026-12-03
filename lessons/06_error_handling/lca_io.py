"""Lesson 6 - lca_io.py: file access + input validation.

New in this lesson: we never let a raw OSError / JSONDecodeError / KeyError
escape to the user. We catch the low-level error and RE-RAISE one of our own
errors with a message that says what to do about it. `raise ... from error`
keeps the original error attached for debugging.
"""

from __future__ import annotations

import csv
import json
import logging
from numbers import Real
from pathlib import Path

from errors import DataFileError, InvalidRecipeError

log = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_FACTORS_FILE = REPO_ROOT / "data" / "emission_factors.csv"


def load_factors(path: Path = DEFAULT_FACTORS_FILE) -> dict[str, float]:
    log.debug("Loading emission factors from %s", path)
    # TODO: wrap this in try/except and re-raise as DataFileError:
    #   FileNotFoundError      -> "Emission factor file not found: ..."
    #   KeyError / ValueError  -> "... must have the columns 'material' and 'kg_co2e_per_kg' ..."
    # Use `raise DataFileError(...) from error` to keep the original error attached.
    with open(path, newline="", encoding="utf-8") as handle:
        factors = {row["material"]: float(row["kg_co2e_per_kg"]) for row in csv.DictReader(handle)}
    log.debug("Loaded %d factors", len(factors))
    return factors


def load_recipe(path: Path) -> dict:
    """Read AND validate a recipe. Returns a dict that is guaranteed to be well-formed."""
    log.debug("Loading recipe from %s", path)
    # TODO: catch FileNotFoundError and json.JSONDecodeError and re-raise as DataFileError.
    #       For bad JSON include the line and column: error.lineno, error.colno, error.msg
    with open(path, encoding="utf-8") as handle:
        recipe = json.load(handle)
    validate_recipe(recipe)
    return recipe


def validate_recipe(recipe: object) -> None:
    """Raise InvalidRecipeError listing EVERY problem found, not just the first one.

    "Validate at the boundary": check data once, when it enters the program,
    so the calculation code can trust it and stay simple.
    """
    if not isinstance(recipe, dict):
        raise InvalidRecipeError("A recipe must be a JSON object: { ... }")

    problems: list[str] = []
    # TODO 1: 'name' must be a non-empty string
    # TODO 2: 'materials' must be a non-empty list
    # TODO 3: for each line (use enumerate to get the index for the message "materials[0] ..."):
    #         - it must be a dict with a string 'type'
    #         - 'kg' missing          -> "materials[i] is missing 'kg' (the mass in kilograms)"
    #         - 'kg' not a number     -> "materials[i] 'kg' must be a number, got ..."
    #           (use isinstance(mass, Real) and remember: True is NOT a number here!)
    #         - 'kg' negative         -> "materials[i] 'kg' cannot be negative, got ..."

    if problems:
        raise InvalidRecipeError("Invalid recipe:\n  - " + "\n  - ".join(problems))
