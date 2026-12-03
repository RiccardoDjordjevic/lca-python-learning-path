"""REQ-01, REQ-02: recipes are read from JSON and validated before any calculation."""

import pytest

from lca_tool.errors import DataFileError, InvalidRecipeError, UnknownFactorError
from lca_tool.factors import DEFAULT_DATA_DIR, FactorDatabase
from lca_tool.recipe import load_product, parse_product
from lca_tool.stages import assess

PRODUCTS = DEFAULT_DATA_DIR / "products"
# unknown_material.json is a well-formed recipe: its problem is found later (see below).
STRUCTURALLY_BROKEN = sorted(
    p for p in (PRODUCTS / "broken").glob("*.json") if p.name != "unknown_material.json"
)


def test_req01_every_example_product_loads():
    for path in PRODUCTS.glob("*.json"):
        product = load_product(path)
        assert product.name
        assert product.mass_kg > 0


def test_req01_laptop_has_all_three_sections():
    laptop = load_product(PRODUCTS / "laptop.json")
    assert len(laptop.materials) == 5
    assert len(laptop.transport) == 3
    assert laptop.use_phase.total_kwh == 160


def test_req01_transport_and_use_phase_are_optional():
    product = parse_product({"name": "Box", "materials": [{"type": "wood", "kg": 1}]})
    assert product.transport == ()
    assert product.use_phase is None


@pytest.mark.parametrize("path", STRUCTURALLY_BROKEN, ids=lambda p: p.name)
def test_req02_broken_recipes_raise_our_errors(path):
    with pytest.raises((DataFileError, InvalidRecipeError)):
        load_product(path)


def test_req02_unknown_material_is_caught_when_calculating():
    product = load_product(PRODUCTS / "broken" / "unknown_material.json")  # parses fine...
    with pytest.raises(UnknownFactorError):                                  # ...but can't be assessed
        assess(product, FactorDatabase.load())


def test_req02_all_problems_reported_together():
    with pytest.raises(InvalidRecipeError) as caught:
        parse_product({
            "name": "x",
            "materials": [{"type": "wood", "kg": -1}],
            "transport": [{"mode": "truck"}],
            "use_phase": {"kwh_per_year": "lots", "years": 2},
        })
    message = str(caught.value)
    for expected in ("materials[0].kg", "transport[0].km", "use_phase.kwh_per_year"):
        assert expected in message
