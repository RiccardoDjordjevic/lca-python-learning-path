"""Lesson 6 - main.py: one place that turns errors into friendly messages.

    python main.py ../../data/products/laptop.json
    python main.py ../../data/products/broken/missing_kg.json
    python main.py ../../data/products/broken/not_valid_json.json -v
    echo $?        # shows the exit code of the last command (0 = success)

Exit codes (a contract with scripts and other programs that call this one):
    0  success
    1  user error (bad input file, unknown material, ...)
    2  bad command-line arguments (argparse does this for us)
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

import calc
import lca_io
from errors import LCAError

log = logging.getLogger("lca")

EXIT_OK = 0
EXIT_USER_ERROR = 1


def setup_logging(verbose: bool) -> None:
    """Logs go to stderr; results go to stdout. That lets you do `python main.py x > out.txt`."""
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.WARNING,
        format="%(levelname)-7s %(name)s: %(message)s",
        stream=sys.stderr,
    )


def run(recipe_path: Path, factors_path: Path) -> float:
    """The happy path, with no try/except. Errors simply propagate up to main()."""
    factors = lca_io.load_factors(factors_path)
    recipe = lca_io.load_recipe(recipe_path)
    breakdown = calc.footprint_by_material(recipe, factors)
    total = calc.total_footprint(breakdown)
    log.info("Computed %d materials for %s", len(breakdown), recipe["name"])
    print(f"{recipe['name']}: {total:.2f} kg CO2e")
    return total


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Footprint of a product recipe, safely.")
    parser.add_argument("recipe", type=Path)
    parser.add_argument("--factors", type=Path, default=lca_io.DEFAULT_FACTORS_FILE)
    parser.add_argument("-v", "--verbose", action="store_true", help="show debug logs")
    args = parser.parse_args(argv)
    setup_logging(args.verbose)

    try:
        run(args.recipe, args.factors)
    except LCAError as error:
        # Expected problems: short, friendly message, no traceback.
        print(f"Error: {error}", file=sys.stderr)
        log.debug("Details:", exc_info=True)
        return EXIT_USER_ERROR
    # Anything else (a bug) is NOT caught: Python prints a full traceback,
    # which is exactly what a developer needs to fix it.
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
