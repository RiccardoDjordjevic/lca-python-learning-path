"""Lesson 4 - calc.py: pure calculation functions.

Rule for this file: NO open(), NO print(), NO input(), NO global state.
Every function gets everything it needs through its arguments and gives
back its answer with `return`. Notice: this file doesn't import csv, json
or pathlib at all. That's the sign the separation worked.
"""

from __future__ import annotations


def calculate_footprint(material: str, mass_kg: float, factors: dict[str, float]) -> float:
    """kg CO2e for `mass_kg` of `material`. Raises ValueError for bad input."""
    key = material.strip().lower()
    if key not in factors:
        raise ValueError(f"Unknown material '{material}'")
    if mass_kg < 0:
        raise ValueError(f"Mass cannot be negative (got {mass_kg})")
    return factors[key] * mass_kg


def footprint_by_material(recipe: dict, factors: dict[str, float]) -> dict[str, float]:
    """{material: kg CO2e} for every line of the recipe (repeated lines are summed)."""
    breakdown: dict[str, float] = {}
    for line in recipe["materials"]:
        emissions = calculate_footprint(line["type"], line["kg"], factors)
        breakdown[line["type"]] = breakdown.get(line["type"], 0.0) + emissions
    return breakdown


def total_footprint(breakdown: dict[str, float]) -> float:
    return sum(breakdown.values())


def shares(breakdown: dict[str, float]) -> dict[str, float]:
    """Each material's share of the total, as a percentage (0-100).

    An all-zero breakdown returns 0% for everything instead of dividing by zero.
    """
    # TODO: compute the total; if it is 0, return 0.0 for every material;
    #       otherwise value / total * 100 for each material.
    raise NotImplementedError("TODO: shares")


def hotspot(breakdown: dict[str, float]) -> str:
    """Name of the material with the largest footprint (the 'hotspot')."""
    # TODO: raise ValueError if `breakdown` is empty, otherwise return the material
    #       with the biggest value. Hint: max(breakdown, key=breakdown.get)
    raise NotImplementedError("TODO: hotspot")
