"""Tests for calc.py. Notice: no files needed, just plain Python values."""

import pytest

import calc

FACTORS = {"steel": 2.0, "wood": 0.5}


def test_footprint_by_material():
    recipe = {"materials": [{"type": "steel", "kg": 2}, {"type": "wood", "kg": 4}]}
    assert calc.footprint_by_material(recipe, FACTORS) == pytest.approx({"steel": 4.0, "wood": 2.0})


def test_shares_add_up_to_100():
    result = calc.shares({"steel": 3.0, "wood": 1.0})
    assert result == pytest.approx({"steel": 75.0, "wood": 25.0})


def test_shares_of_all_zero_breakdown_do_not_crash():
    assert calc.shares({"steel": 0.0}) == {"steel": 0.0}


def test_hotspot_is_the_largest_contributor():
    assert calc.hotspot({"steel": 3.0, "wood": 1.0, "glass": 2.0}) == "steel"


def test_hotspot_of_empty_breakdown_raises():
    with pytest.raises(ValueError):
        calc.hotspot({})
