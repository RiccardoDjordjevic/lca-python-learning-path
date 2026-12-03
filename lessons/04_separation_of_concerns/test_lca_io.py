"""Tests for lca_io.py. pytest's `tmp_path` gives each test a fresh, empty folder."""

import json

import pytest

import lca_io


def test_load_factors_from_a_small_csv(tmp_path):
    csv_file = tmp_path / "factors.csv"
    csv_file.write_text("material,kg_co2e_per_kg\nsteel,2.5\nwood,0.3\n")
    assert lca_io.load_factors(csv_file) == {"steel": 2.5, "wood": 0.3}


def test_load_recipe(tmp_path):
    recipe_file = tmp_path / "chair.json"
    recipe_file.write_text(json.dumps({"name": "Chair", "materials": []}))
    assert lca_io.load_recipe(recipe_file)["name"] == "Chair"


def test_write_then_read_breakdown_csv(tmp_path):
    out = tmp_path / "result.csv"
    lca_io.write_breakdown_csv(out, {"steel": 4.0, "wood": 2.0})
    assert out.read_text().splitlines() == ["material,kg_co2e", "steel,4.0", "wood,2.0"]


def test_default_factor_file_exists():
    assert lca_io.DEFAULT_FACTORS_FILE.exists()
    assert lca_io.load_factors()["steel"] == pytest.approx(2.8639)
