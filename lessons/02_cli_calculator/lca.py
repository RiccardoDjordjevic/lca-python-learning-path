"""Lesson 2 - A tiny CLI calculator.

Design lesson: a clean function signature is your first "API".

    python lca.py --material steel --mass 5
    python lca.py --list
    python lca.py --help

main() is GLUE. It does only three things:
    1. parse the arguments
    2. call the real function
    3. print the result
All the real logic lives in small functions you can test without a terminal.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "emission_factors.csv"


def load_factors(path: Path) -> dict[str, float]:
    """Read the CSV and return {material: kg CO2e per kg}. (Same as lesson 1.)"""
    with open(path, newline="", encoding="utf-8") as handle:
        return {row["material"]: float(row["kg_co2e_per_kg"]) for row in csv.DictReader(handle)}


def calculate_footprint(material: str, mass_kg: float, factors: dict[str, float]) -> float:
    """Return kg CO2e for `mass_kg` of `material`.

    This is a PURE function: same inputs -> same output, no printing,
    no files, no global variables. That is what makes it easy to test.

    Raises:
        ValueError: if the material is unknown or the mass is negative.
    """
    key = material.strip().lower()
    if key not in factors:
        known = ", ".join(sorted(factors))
        raise ValueError(f"Unknown material '{material}'. Known materials: {known}")
    if mass_kg < 0:
        raise ValueError(f"Mass cannot be negative (got {mass_kg})")
    return factors[key] * mass_kg


def build_parser() -> argparse.ArgumentParser:
    """Describe the command-line interface. Kept separate so tests can use it."""
    parser = argparse.ArgumentParser(
        description="Cradle-to-gate carbon footprint of a single material.",
    )
    parser.add_argument("--material", help="material name, e.g. steel")
    parser.add_argument("--mass", type=float, help="mass in kg, e.g. 5")
    parser.add_argument("--list", action="store_true", help="list known materials and exit")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Glue: parse -> calculate -> print. Returns a process exit code (0 = success)."""
    parser = build_parser()
    args = parser.parse_args(argv)
    factors = load_factors(DATA_FILE)

    if args.list:
        for name in sorted(factors):
            print(f"{name:<20} {factors[name]:>10.4f} kg CO2e/kg")
        return 0

    if args.material is None or args.mass is None:
        parser.error("--material and --mass are both required (or use --list)")

    try:
        result = calculate_footprint(args.material, args.mass, factors)
    except ValueError as error:
        print(f"Error: {error}")
        return 1

    print(f"{args.mass:g} kg of {args.material} = {result:.2f} kg CO2e")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
