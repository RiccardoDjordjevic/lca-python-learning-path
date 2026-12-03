"""Lesson 7 - grid.py: use-phase emissions with a LIVE electricity factor.

    python grid.py --kwh 40
    python grid.py --kwh 40 --postcode RG10
    python grid.py --kwh 40 --offline     # skip the API

Compare the live number with the annual average in data/energy_factors.csv.
Run it at different times of day: the grid is cleaner when it's windy and sunny.
"""

from __future__ import annotations

import argparse
import csv
import logging
import sys
from pathlib import Path

import carbon_intensity as ci

ENERGY_FILE = Path(__file__).resolve().parents[2] / "data" / "energy_factors.csv"


def load_annual_grid_factor(path: Path = ENERGY_FILE) -> float:
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["energy"] == "electricity_uk":
                return float(row["kg_co2e_per_unit"])
    raise LookupError(f"No 'electricity_uk' row in {path}")


def use_phase_emissions(kwh: float, kg_per_kwh: float) -> float:
    """Pure function: kWh x factor."""
    if kwh < 0:
        raise ValueError("Energy use cannot be negative")
    return kwh * kg_per_kwh


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Electricity emissions, live vs annual average.")
    parser.add_argument("--kwh", type=float, required=True, help="electricity used, in kWh")
    parser.add_argument("--postcode", help="UK outward postcode for a regional value, e.g. RG10")
    parser.add_argument("--offline", action="store_true", help="don't call the API")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.WARNING)

    annual = load_annual_grid_factor()
    print(f"Annual average : {use_phase_emissions(args.kwh, annual):7.2f} kg CO2e "
          f"({annual * 1000:.0f} gCO2/kWh)")

    if args.offline:
        return 0

    factor, source = ci.grid_factor_kg_per_kwh(annual)
    print(f"Right now      : {use_phase_emissions(args.kwh, factor):7.2f} kg CO2e "
          f"({factor * 1000:.0f} gCO2/kWh, {source})")

    if args.postcode:
        try:
            region, grams = ci.fetch_regional_intensity(args.postcode)
        except ci.CarbonIntensityError as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1
        print(f"{region:<15}: {use_phase_emissions(args.kwh, grams / 1000):7.2f} kg CO2e "
              f"({grams:.0f} gCO2/kWh, regional forecast)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
