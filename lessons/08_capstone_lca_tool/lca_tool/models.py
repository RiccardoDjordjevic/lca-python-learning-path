"""The domain model: plain data, no behaviour that touches files or the network.

A @dataclass is a class that mostly holds data. Python writes __init__,
__repr__ and __eq__ for you. `frozen=True` makes instances read-only, so
nothing can quietly change a result after it has been calculated.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class MaterialInput:
    type: str
    kg: float


@dataclass(frozen=True)
class TransportLeg:
    mode: str
    km: float
    description: str = ""


@dataclass(frozen=True)
class UsePhase:
    kwh_per_year: float
    years: float

    @property
    def total_kwh(self) -> float:
        return self.kwh_per_year * self.years


@dataclass(frozen=True)
class Product:
    name: str
    materials: tuple[MaterialInput, ...]
    transport: tuple[TransportLeg, ...] = ()
    use_phase: UsePhase | None = None
    functional_unit: str = ""

    @property
    def mass_kg(self) -> float:
        """Total product mass: what gets carried in every transport leg."""
        return sum(m.kg for m in self.materials)


@dataclass(frozen=True)
class StageResult:
    """The footprint of ONE life-cycle stage, with a per-item breakdown."""

    stage: str
    details: dict[str, float] = field(default_factory=dict)

    @property
    def kg_co2e(self) -> float:
        return sum(self.details.values())


@dataclass(frozen=True)
class Assessment:
    """The full result: one StageResult per life-cycle stage."""

    product: Product
    stages: tuple[StageResult, ...]
    grid_source: str = ""

    @property
    def total_kg_co2e(self) -> float:
        return sum(s.kg_co2e for s in self.stages)
