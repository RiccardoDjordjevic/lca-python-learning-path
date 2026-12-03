"""Lesson 1 - Emission factor lookup (CSV -> function).

Design lesson: separate DATA from LOGIC.

    load_factors()  -> knows about files and CSV.   Knows nothing about CO2 maths.
    get_factor()    -> knows how to look something up in a dict.
    calculate()     -> knows the maths.              Knows nothing about files.

Run it from this folder:
    python lookup.py
"""

from __future__ import annotations

import csv
from pathlib import Path

# Build the path from THIS file's location, not from wherever you typed `python`.
# parents[0] = 01_factor_lookup, parents[1] = lessons, parents[2] = repo root
DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "emission_factors.csv"


def load_factors(path: Path) -> dict[str, float]:
    """Read the CSV once and return {material_name: kg CO2e per kg}.

    Example of the returned value:
        {"steel": 2.8639, "aluminium": 9.1159, ...}
    """
    factors: dict[str, float] = {}
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            # CSV values are always strings: convert the number explicitly.
            factors[row["material"]] = float(row["kg_co2e_per_kg"])
    return factors


def get_factor(factors: dict[str, float], material: str) -> float:
    """Return the emission factor (kg CO2e / kg) for one material.

    Note: we pass `factors` in as an argument instead of reading a global
    variable. The function's inputs are all visible in its signature, so it
    is easy to understand and easy to test.
    """
    return factors[material.strip().lower()]


def calculate(factors: dict[str, float], material: str, mass_kg: float) -> float:
    """Return the cradle-to-gate footprint in kg CO2e for `mass_kg` of `material`."""
    return get_factor(factors, material) * mass_kg


if __name__ == "__main__":
    # This block only runs when you execute the file directly (python lookup.py),
    # not when another file or a test does `import lookup`.
    factors = load_factors(DATA_FILE)
    print(f"Loaded {len(factors)} emission factors from {DATA_FILE.name}")
    for material, mass in [("steel", 5), ("aluminium", 5), ("wood", 5)]:
        print(f"{mass} kg of {material:<10} -> {calculate(factors, material, mass):8.2f} kg CO2e")
