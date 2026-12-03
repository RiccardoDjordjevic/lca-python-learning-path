"""Lesson 6 - calc.py: pure functions, now raising our own UnknownMaterialError."""

from __future__ import annotations

from errors import UnknownMaterialError


def calculate_footprint(material: str, mass_kg: float, factors: dict[str, float]) -> float:
    key = material.strip().lower()
    if key not in factors:
        raise UnknownMaterialError(material, sorted(factors))
    if mass_kg < 0:
        raise ValueError(f"Mass cannot be negative (got {mass_kg})")
    return factors[key] * mass_kg


def footprint_by_material(recipe: dict, factors: dict[str, float]) -> dict[str, float]:
    breakdown: dict[str, float] = {}
    for line in recipe["materials"]:
        emissions = calculate_footprint(line["type"], line["kg"], factors)
        breakdown[line["type"]] = breakdown.get(line["type"], 0.0) + emissions
    return breakdown


def total_footprint(breakdown: dict[str, float]) -> float:
    return sum(breakdown.values())
