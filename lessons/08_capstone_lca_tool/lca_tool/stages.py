"""The calculation engine: one pure function per life-cycle stage.

    [materials] --> [transport] --> [use] --> (end of life: your extension!)

Each stage function takes a Product plus the factors it needs and returns a
StageResult. No files, no network, no printing: that's what makes the engine
easy to test, and easy to extend with new stages.
"""

from __future__ import annotations

from lca_tool.factors import FactorDatabase
from lca_tool.models import Assessment, Product, StageResult

KG_PER_TONNE = 1000


def materials_stage(product: Product, db: FactorDatabase) -> StageResult:
    """Cradle-to-gate emissions of every material: mass (kg) x factor (kg CO2e/kg)."""
    details: dict[str, float] = {}
    for line in product.materials:
        details[line.type] = details.get(line.type, 0.0) + line.kg * db.material(line.type)
    return StageResult("materials", details)


def transport_stage(product: Product, db: FactorDatabase) -> StageResult:
    """Freight emissions: (product mass in tonnes x km) x factor (kg CO2e per tonne.km).

    Each leg's details key is "<mode>: <description>" (or just the mode if
    there is no description), so the report shows WHICH leg is the problem.
    """
    tonnes = product.mass_kg / KG_PER_TONNE
    details: dict[str, float] = {}
    for leg in product.transport:
        label = f"{leg.mode}: {leg.description}" if leg.description else leg.mode
        details[label] = details.get(label, 0.0) + tonnes * leg.km * db.transport_mode(leg.mode)
    return StageResult("transport", details)


def use_stage(product: Product, grid_kg_per_kwh: float) -> StageResult:
    """Electricity used over the product's life x grid factor. Empty if no use phase."""
    if product.use_phase is None:
        return StageResult("use", {})
    return StageResult("use", {"electricity": product.use_phase.total_kwh * grid_kg_per_kwh})


def assess(
    product: Product,
    db: FactorDatabase,
    grid_kg_per_kwh: float | None = None,
    grid_source: str = "annual average (DESNZ 2025)",
) -> Assessment:
    """Run every stage and bundle the results.

    If no grid factor is given, use the annual average from the database.
    """
    if grid_kg_per_kwh is None:
        grid_kg_per_kwh = db.electricity_kg_per_kwh
    stages = (
        materials_stage(product, db),
        transport_stage(product, db),
        use_stage(product, grid_kg_per_kwh),
    )
    return Assessment(product=product, stages=stages, grid_source=grid_source)
