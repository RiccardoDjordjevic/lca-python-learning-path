"""Lesson 4 - lca_io.py: everything that touches the outside world (files).

Why not call this file `io.py`? Python already has a built-in module called
`io`. A file named io.py in your folder would SHADOW it, and libraries that do
`import io` would get your file instead and break in confusing ways.
Never name your files after standard-library modules (io, csv, json, math, ...).

Rule for this file: it may read and write files, but it does NO maths.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_FACTORS_FILE = REPO_ROOT / "data" / "emission_factors.csv"


def load_factors(path: Path = DEFAULT_FACTORS_FILE) -> dict[str, float]:
    """Read the emission-factor CSV -> {material: kg CO2e per kg}."""
    with open(path, newline="", encoding="utf-8") as handle:
        return {row["material"]: float(row["kg_co2e_per_kg"]) for row in csv.DictReader(handle)}


def load_recipe(path: Path) -> dict:
    """Read a product recipe JSON file -> dict."""
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def write_breakdown_csv(path: Path, breakdown: dict[str, float]) -> None:
    """Write {material: kg CO2e} to a CSV file with a header row."""
    # TODO: open `path` for writing (mode "w", newline=""), create csv.writer(handle),
    #       write the header ["material", "kg_co2e"], then one row per material
    #       with the value rounded to 4 decimals.
    raise NotImplementedError("TODO: write_breakdown_csv")
