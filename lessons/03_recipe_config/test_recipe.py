"""Tests for lesson 3. Run from this folder:  pytest -v"""

from pathlib import Path

import pytest

from recipe import footprint_by_material, load_recipe, main, total_footprint

PRODUCTS = Path(__file__).resolve().parents[2] / "data" / "products"
FACTORS = {"steel": 2.0, "wood": 0.5}


def test_load_recipe_reads_the_tshirt():
    recipe = load_recipe(PRODUCTS / "tshirt.json")
    assert recipe["name"] == "T-shirt"
    assert len(recipe["materials"]) == 3


def test_footprint_by_material():
    recipe = {"name": "Chair", "materials": [{"type": "steel", "kg": 2}, {"type": "wood", "kg": 4}]}
    assert footprint_by_material(recipe, FACTORS) == pytest.approx({"steel": 4.0, "wood": 2.0})


def test_repeated_material_lines_are_added_together():
    recipe = {"name": "Table", "materials": [{"type": "wood", "kg": 1}, {"type": "wood", "kg": 3}]}
    assert footprint_by_material(recipe, FACTORS) == pytest.approx({"wood": 2.0})


def test_total_footprint():
    assert total_footprint({"steel": 4.0, "wood": 2.0}) == pytest.approx(6.0)


def test_total_of_empty_breakdown_is_zero():
    assert total_footprint({}) == 0


def test_main_runs_on_every_product(capsys):
    for product_file in PRODUCTS.glob("*.json"):
        assert main([str(product_file)]) == 0
        assert "TOTAL" in capsys.readouterr().out
