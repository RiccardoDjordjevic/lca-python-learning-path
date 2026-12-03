"""Command-line interface: the only place that knows about argv, stdout and exit codes.

    python -m lca_tool ../../data/products/laptop.json
    python -m lca_tool ../../data/products/laptop.json --live-grid
    python -m lca_tool ../../data/products/*.json --csv results.csv
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from lca_tool import __version__, grid
from lca_tool.errors import LCAError
from lca_tool.factors import DEFAULT_DATA_DIR, FactorDatabase
from lca_tool.recipe import load_product
from lca_tool.report import format_text, write_csv
from lca_tool.stages import assess

EXIT_OK, EXIT_USER_ERROR = 0, 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="lca_tool", description="Product carbon footprint.")
    parser.add_argument("recipes", nargs="+", type=Path, help="one or more product JSON files")
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--live-grid", action="store_true",
                        help="use the live UK grid intensity for the use phase")
    parser.add_argument("--csv", type=Path, help="write detailed results to this CSV file")
    parser.add_argument("-v", "--verbose", action="store_true")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.WARNING,
        format="%(levelname)-7s %(name)s: %(message)s",
    )
    try:
        db = FactorDatabase.load(args.data_dir)
        grid_factor, grid_source = None, "annual average (DESNZ 2025)"
        if args.live_grid:
            grid_factor, grid_source = grid.grid_factor_kg_per_kwh(db.electricity_kg_per_kwh)

        assessments = []
        for path in args.recipes:
            assessment = assess(load_product(path), db, grid_factor, grid_source)
            assessments.append(assessment)
            print(format_text(assessment), end="\n\n")

        if args.csv:
            write_csv(args.csv, assessments)
            print(f"Saved results to {args.csv}")
    except LCAError as error:
        print(f"Error: {error}", file=sys.stderr)
        return EXIT_USER_ERROR
    return EXIT_OK
