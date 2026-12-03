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
    # TODO 1: normalise the name (strip + lower)
    # TODO 2: unknown material -> raise ValueError listing the known materials
    # TODO 3: negative mass     -> raise ValueError mentioning "negative"
    # TODO 4: return factor * mass
    raise NotImplementedError("TODO: calculate_footprint")


def build_parser() -> argparse.ArgumentParser:
    """Describe the command-line interface. Kept separate so tests can use it."""
    parser = argparse.ArgumentParser(
        description="Cradle-to-gate carbon footprint of a single material.",
    )
    # TODO: add --material (a string), --mass (type=float) and --list (action="store_true")
    #       Give each one a help="..." text.
    return parser


def main(argv: list[str] | None = None) -> int:
    """Glue: parse -> calculate -> print. Returns a process exit code (0 = success)."""
    parser = build_parser()
    args = parser.parse_args(argv)
    factors = load_factors(DATA_FILE)

    # TODO 1: if args.list: print every material with its factor, then return 0
    # TODO 2: if --material or --mass is missing: parser.error("...")
    # TODO 3: call calculate_footprint inside try/except ValueError:
    #         on error print f"Error: {error}" and return 1
    # TODO 4: print e.g. "5 kg of steel = 14.32 kg CO2e" and return 0
    raise NotImplementedError("TODO: main")


if __name__ == "__main__":
    raise SystemExit(main())
