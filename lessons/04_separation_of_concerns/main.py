"""Lesson 4 - main.py: the glue that wires lca_io and calc together.

    python main.py ../../data/products/bicycle.json
    python main.py ../../data/products/bicycle.json --csv bicycle_result.csv
"""

from __future__ import annotations

import argparse
from pathlib import Path

import calc
import lca_io


def format_report(name: str, breakdown: dict[str, float]) -> str:
    """Turn results into text. Returns a string instead of printing, so it is testable."""
    total = calc.total_footprint(breakdown)
    percent = calc.shares(breakdown)
    lines = [f"Product: {name}"]
    # TODO 1: for each material, biggest first, append a line like
    #         "  steel                   25.78 kg CO2e  (68.3%)"
    #         Hint: sorted(breakdown.items(), key=lambda item: -item[1])
    # TODO 2: append the TOTAL line
    # TODO 3: if breakdown is not empty, append f"  Hotspot: {calc.hotspot(breakdown)}"
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Footprint of a product recipe.")
    parser.add_argument("recipe", type=Path, help="path to a product JSON file")
    parser.add_argument("--csv", type=Path, help="also save the breakdown to this CSV file")
    args = parser.parse_args(argv)

    factors = lca_io.load_factors()                          # I/O
    recipe = lca_io.load_recipe(args.recipe)                 # I/O
    breakdown = calc.footprint_by_material(recipe, factors)  # logic
    print(format_report(recipe["name"], breakdown))          # output
    if args.csv:
        lca_io.write_breakdown_csv(args.csv, breakdown)      # I/O
        print(f"Saved breakdown to {args.csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
