"""Build the course's emission-factor CSV files from the official UK Government data.

Source: UK Government GHG Conversion Factors for Company Reporting 2025
        (DESNZ / Defra), "flat file" version.
        https://www.gov.uk/government/publications/greenhouse-gas-reporting-conversion-factors-2025
Licence: Open Government Licence v3.0
        https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/

You do NOT need to run this script to do the lessons: its output is already
committed in data/. It's here because a real LCA tool always needs a
reproducible answer to "where did this number come from?". Read it after
lesson 4 and see how many of the course's ideas you recognise.

Usage (from the repository root):
    pip install openpyxl
    python scripts/build_factors.py
"""

from __future__ import annotations

import csv
import sys
import urllib.request
from pathlib import Path

SOURCE_URL = (
    "https://assets.publishing.service.gov.uk/media/6846b6ea57f3515d9611f0dd/"
    "ghg-conversion-factors-2025-flat-format.xlsx"
)
SOURCE_NAME = "UK DESNZ GHG Conversion Factors 2025 (OGL v3.0)"

REPO_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_ROOT / "data"
CACHE_FILE = DATA_DIR / "raw" / "ghg-conversion-factors-2025-flat-format.xlsx"

# Column positions in the flat file's "Factors by Category" sheet.
COL_LEVEL1, COL_LEVEL2, COL_LEVEL3, COL_LEVEL4, COL_TEXT, COL_UOM, COL_GHG, COL_VALUE = (
    2, 3, 4, 5, 6, 7, 8, 9,
)

# friendly course name -> (Level 2, Level 3) in the "Material use" category.
# We take the "Primary material production" factor (cradle-to-gate, virgin material).
MATERIALS = {
    "steel": ("Metal", "Metal: steel cans"),
    "aluminium": ("Metal", "Metal: aluminium cans and foil (excl. forming)"),
    "mixed_metals": ("Construction", "Metals"),
    "glass": ("Other", "Glass"),
    "wood": ("Construction", "Wood"),
    "concrete": ("Construction", "Concrete"),
    "bricks": ("Construction", "Bricks"),
    "aggregates": ("Construction", "Aggregates"),
    "asphalt": ("Construction", "Asphalt"),
    "insulation": ("Construction", "Insulation"),
    "plasterboard": ("Construction", "Plasterboard"),
    "rubber_tyres": ("Construction", "Tyres"),
    "mineral_oil": ("Construction", "Mineral oil"),
    "plastic_average": ("Plastic", "Plastics: average plastics"),
    "plastic_film": ("Plastic", "Plastics: average plastic film"),
    "plastic_rigid": ("Plastic", "Plastics: average plastic rigid"),
    "hdpe": ("Plastic", "Plastics: HDPE (incl. forming)"),
    "ldpe": ("Plastic", "Plastics: LDPE and LLDPE (incl. forming)"),
    "pet": ("Plastic", "Plastics: PET (incl. forming)"),
    "pp": ("Plastic", "Plastics: PP (incl. forming)"),
    "ps": ("Plastic", "Plastics: PS (incl. forming)"),
    "pvc": ("Plastic", "Plastics: PVC (incl. forming)"),
    "paper": ("Paper", "Paper and board: paper"),
    "cardboard": ("Paper", "Paper and board: board"),
    "textiles": ("Other", "Clothing"),
    "food_and_drink": ("Other", "Food and drink"),
    "battery_li_ion": ("Electrical items", "Batteries - Li ion"),
    "electronics_it": ("Electrical items", "Electrical items - IT"),
    "electronics_small": ("Electrical items", "Electrical items - small"),
}

# friendly course name -> (Level 1, Level 2, Level 3, Column Text); unit is tonne.km
TRANSPORT = {
    "truck": ("Freighting goods", "HGV (all diesel)", "All HGVs", "Average laden"),
    "van": ("Freighting goods", "Vans", "Average (up to 3.5 tonnes)", "Diesel"),
    "rail": ("Freighting goods", "Rail", "Freight train", None),
    "container_ship": ("Freighting goods", "Cargo ship", "Container ship", None),
    "air_short_haul": ("Freighting goods", "Freight flights", "Short-haul, to/from UK", "With RF"),
    "air_long_haul": ("Freighting goods", "Freight flights", "Long-haul, to/from UK", "With RF"),
}


def download(url: str, destination: Path) -> Path:
    """Download the source file once; reuse the cached copy afterwards."""
    if destination.exists():
        print(f"Using cached file {destination.relative_to(REPO_ROOT)}")
        return destination
    destination.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {url} ...")
    with urllib.request.urlopen(url, timeout=60) as response:
        destination.write_bytes(response.read())
    return destination


def read_rows(xlsx_path: Path) -> list[tuple]:
    """Return every row of the flat file's factor sheet as a tuple."""
    try:
        import openpyxl
    except ImportError:
        sys.exit("This script needs openpyxl: run `pip install openpyxl` first.")
    workbook = openpyxl.load_workbook(xlsx_path, read_only=True)
    sheet = workbook["Factors by Category"]
    return [row for row in sheet.iter_rows(values_only=True) if len(row) > COL_VALUE]


def find_factor(rows: list[tuple], match: dict[int, object]) -> float:
    """Find the single kg CO2e value whose columns equal every item in `match`."""
    hits = [
        row
        for row in rows
        if row[COL_GHG] == "kg CO2e" and all(row[col] == value for col, value in match.items())
    ]
    if len(hits) != 1 or hits[0][COL_VALUE] is None:
        raise LookupError(f"Expected exactly one factor for {match}, found {len(hits)}")
    return float(hits[0][COL_VALUE])


def build_materials(rows: list[tuple]) -> list[dict]:
    out = []
    for name, (level2, level3) in MATERIALS.items():
        per_tonne = find_factor(
            rows,
            {
                COL_LEVEL1: "Material use",
                COL_LEVEL2: level2,
                COL_LEVEL3: level3,
                COL_TEXT: "Primary material production",
            },
        )
        out.append(
            {
                "material": name,
                "category": level2.lower(),
                "kg_co2e_per_kg": round(per_tonne / 1000, 5),  # source is per tonne
                "source_name": level3,
                "source": SOURCE_NAME,
            }
        )
    return out


def build_transport(rows: list[tuple]) -> list[dict]:
    out = []
    for mode, (level1, level2, level3, text) in TRANSPORT.items():
        match = {COL_LEVEL1: level1, COL_LEVEL2: level2, COL_LEVEL3: level3, COL_UOM: "tonne.km"}
        if text is not None:
            match[COL_TEXT] = text
        else:
            match[COL_LEVEL4] = "Average"  # ships have a size class; take the average
        if level2 == "Rail":
            match.pop(COL_LEVEL4)
        out.append(
            {
                "mode": mode,
                "kg_co2e_per_tonne_km": find_factor(rows, match),
                "source_name": " / ".join(str(x) for x in (level2, level3, text) if x),
                "source": SOURCE_NAME,
            }
        )
    return out


def build_energy(rows: list[tuple]) -> list[dict]:
    value = find_factor(
        rows, {COL_LEVEL1: "UK electricity", COL_LEVEL3: "Electricity: UK", COL_UOM: "kWh"}
    )
    return [
        {
            "energy": "electricity_uk",
            "unit": "kWh",
            "kg_co2e_per_unit": value,
            "source_name": "UK electricity, generation (annual average)",
            "source": SOURCE_NAME,
        }
    ]


def write_csv(path: Path, records: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)
    print(f"Wrote {len(records):>3} rows -> {path.relative_to(REPO_ROOT)}")


def main() -> None:
    rows = read_rows(download(SOURCE_URL, CACHE_FILE))
    write_csv(DATA_DIR / "emission_factors.csv", build_materials(rows))
    write_csv(DATA_DIR / "transport_factors.csv", build_transport(rows))
    write_csv(DATA_DIR / "energy_factors.csv", build_energy(rows))


if __name__ == "__main__":
    main()
