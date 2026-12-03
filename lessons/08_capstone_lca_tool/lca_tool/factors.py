"""Loading emission factors. This is the only module that reads the factor CSVs."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

from lca_tool.errors import DataFileError, UnknownFactorError

DEFAULT_DATA_DIR = Path(__file__).resolve().parents[3] / "data"


def _read_csv(path: Path, key_column: str, value_column: str) -> dict[str, float]:
    try:
        with open(path, newline="", encoding="utf-8") as handle:
            return {row[key_column]: float(row[value_column]) for row in csv.DictReader(handle)}
    except FileNotFoundError as error:
        raise DataFileError(f"Factor file not found: {path}") from error
    except (KeyError, ValueError) as error:
        raise DataFileError(f"Bad factor file {path}: {error}") from error


@dataclass(frozen=True)
class FactorDatabase:
    materials: dict[str, float]        # kg CO2e per kg
    transport: dict[str, float]        # kg CO2e per tonne.km
    electricity_kg_per_kwh: float      # kg CO2e per kWh (annual average)

    @classmethod
    def load(cls, data_dir: Path = DEFAULT_DATA_DIR) -> FactorDatabase:
        energy = _read_csv(data_dir / "energy_factors.csv", "energy", "kg_co2e_per_unit")
        if "electricity_uk" not in energy:
            raise DataFileError("energy_factors.csv has no 'electricity_uk' row")
        return cls(
            materials=_read_csv(data_dir / "emission_factors.csv", "material", "kg_co2e_per_kg"),
            transport=_read_csv(
                data_dir / "transport_factors.csv", "mode", "kg_co2e_per_tonne_km"
            ),
            electricity_kg_per_kwh=energy["electricity_uk"],
        )

    def material(self, name: str) -> float:
        if name not in self.materials:
            raise UnknownFactorError("material", name, sorted(self.materials))
        return self.materials[name]

    def transport_mode(self, mode: str) -> float:
        if mode not in self.transport:
            raise UnknownFactorError("transport mode", mode, sorted(self.transport))
        return self.transport[mode]
