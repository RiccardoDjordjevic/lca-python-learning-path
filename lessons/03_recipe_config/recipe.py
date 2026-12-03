"""Lesson 3 - A product "recipe" config file.

Design lesson: CONFIGURATION vs CODE.

The product (its bill of materials) lives in a JSON file in data/products/.
This script is a generic engine: to model a different product you change
the JSON file, never the Python.

    python recipe.py ../../data/products/tshirt.json
    python recipe.py ../../data/products/bicycle.json
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "emission_factors.csv"


def load_factors(path: Path) -> dict[str, float]:
    with open(path, newline="", encoding="utf-8") as handle:
        return {row["material"]: float(row["kg_co2e_per_kg"]) for row in csv.DictReader(handle)}


def load_recipe(path: Path) -> dict:
    """Read a product recipe JSON file and return it as a Python dict."""
    # TODO: open the file and return json.load(handle). Nothing else!
    raise NotImplementedError("TODO: load_recipe")


def calculate_footprint(material: str, mass_kg: float, factors: dict[str, float]) -> float:
    """Same pure function as lesson 2."""
    key = material.strip().lower()
    if key not in factors:
        raise ValueError(f"Unknown material '{material}'")
    if mass_kg < 0:
        raise ValueError(f"Mass cannot be negative (got {mass_kg})")
    return factors[key] * mass_kg


def footprint_by_material(recipe: dict, factors: dict[str, float]) -> dict[str, float]:
    """Return {material: kg CO2e} for every line in the recipe's bill of materials.

    If the same material appears twice, the two lines are added together.
    """
    # TODO: loop over recipe["materials"]; each line looks like {"type": "steel", "kg": 2.0}
    #       Call calculate_footprint for each line and ADD the result into a dict.
    #       Hint: breakdown.get(material, 0.0) returns 0.0 the first time.
    raise NotImplementedError("TODO: footprint_by_material")


def total_footprint(breakdown: dict[str, float]) -> float:
    """Sum of a breakdown dict."""
    # TODO: one line
    raise NotImplementedError("TODO: total_footprint")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Footprint of a product recipe (JSON).")
    parser.add_argument("recipe", type=Path, help="path to a product JSON file")
    args = parser.parse_args(argv)

    factors = load_factors(DATA_FILE)
    recipe = load_recipe(args.recipe)
    breakdown = footprint_by_material(recipe, factors)
    total = total_footprint(breakdown)

    print(f"Product: {recipe['name']}")
    for material, emissions in sorted(breakdown.items(), key=lambda item: -item[1]):
        share = emissions / total * 100 if total else 0
        print(f"  {material:<20} {emissions:8.2f} kg CO2e  ({share:4.1f}%)")
    print(f"  {'TOTAL':<20} {total:8.2f} kg CO2e")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
