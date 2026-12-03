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
    try:
        with open(path, newline="", encoding="utf-8") as handle:
            factors = {
                row["material"]: float(row["kg_co2e_per_kg"]) for row in csv.DictReader(handle)
            }
    except FileNotFoundError as error:
        raise DataFileError(f"Emission factor file not found: {path}") from error
    except (KeyError, ValueError) as error:
        raise DataFileError(
            f"{path} must have the columns 'material' and 'kg_co2e_per_kg' with numeric "
            f"factors ({error})"
        ) from error
    log.debug("Loaded %d factors", len(factors))
    return factors


def load_recipe(path: Path) -> dict:
    """Read AND validate a recipe. Returns a dict that is guaranteed to be well-formed."""
    log.debug("Loading recipe from %s", path)
    try:
        with open(path, encoding="utf-8") as handle:
            recipe = json.load(handle)
    except FileNotFoundError as error:
        raise DataFileError(f"Recipe file not found: {path}") from error
    except json.JSONDecodeError as error:
        raise DataFileError(
            f"{path} is not valid JSON (line {error.lineno}, column {error.colno}): {error.msg}"
        ) from error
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
    if not isinstance(recipe.get("name"), str) or not recipe.get("name"):
        problems.append("'name' must be a non-empty string")

    materials = recipe.get("materials")
    if not isinstance(materials, list) or not materials:
        problems.append("'materials' must be a non-empty list")
        materials = []

    for index, line in enumerate(materials):
        where = f"materials[{index}]"
        if not isinstance(line, dict):
            problems.append(f"{where} must be an object like {{\"type\": \"steel\", \"kg\": 1.0}}")
            continue
        if not isinstance(line.get("type"), str):
            problems.append(f"{where} is missing 'type' (the material name)")
        mass = line.get("kg")
        # bool is a subclass of int in Python, so exclude it explicitly.
        if mass is None:
            problems.append(f"{where} is missing 'kg' (the mass in kilograms)")
        elif not isinstance(mass, Real) or isinstance(mass, bool):
            problems.append(f"{where} 'kg' must be a number, got {mass!r}")
        elif mass < 0:
            problems.append(f"{where} 'kg' cannot be negative, got {mass}")

    if problems:
        raise InvalidRecipeError("Invalid recipe:\n  - " + "\n  - ".join(problems))
