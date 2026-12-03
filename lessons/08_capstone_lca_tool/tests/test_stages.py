"""REQ-04 .. REQ-07: the calculation engine. All numbers are checkable by hand.

tiny_db (see conftest.py): steel 2.0 kg/kg, wood 0.5 kg/kg,
truck 0.1 kg/t.km, container_ship 0.01 kg/t.km, electricity 0.2 kg/kWh.
"""

import pytest

from lca_tool.models import MaterialInput, Product, TransportLeg, UsePhase
from lca_tool.stages import assess, materials_stage, transport_stage, use_stage

CHAIR = Product(
    name="Chair",
    materials=(MaterialInput("steel", 3.0), MaterialInput("wood", 7.0)),   # 10 kg total
    transport=(TransportLeg("container_ship", 10_000, "Asia to UK"), TransportLeg("truck", 200)),
)
LAMP = Product(
    name="Lamp",
    materials=(MaterialInput("steel", 1.0),),
    use_phase=UsePhase(kwh_per_year=25, years=4),
)


def test_req04_materials_stage(tiny_db):
    result = materials_stage(CHAIR, tiny_db)
    assert result.details == pytest.approx({"steel": 6.0, "wood": 3.5})
    assert result.kg_co2e == pytest.approx(9.5)


def test_req04_repeated_materials_are_summed(tiny_db):
    product = Product("Stool", (MaterialInput("wood", 1), MaterialInput("wood", 1)))
    assert materials_stage(product, tiny_db).details == pytest.approx({"wood": 1.0})


def test_req05_transport_stage_uses_tonne_km(tiny_db):
    # 10 kg = 0.01 t.  Ship: 0.01 t x 10000 km x 0.01 = 1.0.  Truck: 0.01 x 200 x 0.1 = 0.2
    result = transport_stage(CHAIR, tiny_db)
    assert result.details == pytest.approx({"container_ship: Asia to UK": 1.0, "truck": 0.2})


def test_req05_no_transport_legs_means_zero(tiny_db):
    assert transport_stage(LAMP, tiny_db).kg_co2e == 0


def test_req06_use_stage(tiny_db):
    # 25 kWh/yr x 4 yr x 0.2 kg/kWh = 20 kg
    assert use_stage(LAMP, 0.2).kg_co2e == pytest.approx(20.0)


def test_req06_no_use_phase_means_zero():
    assert use_stage(CHAIR, 0.2).kg_co2e == 0


def test_req07_assess_runs_every_stage_in_order(tiny_db):
    result = assess(LAMP, tiny_db)
    assert [s.stage for s in result.stages] == ["materials", "transport", "use"]
    assert result.total_kg_co2e == pytest.approx(2.0 + 0 + 20.0)


def test_req07_custom_grid_factor_overrides_the_average(tiny_db):
    result = assess(LAMP, tiny_db, grid_kg_per_kwh=0.1, grid_source="live")
    assert result.stages[2].kg_co2e == pytest.approx(10.0)
    assert result.grid_source == "live"
