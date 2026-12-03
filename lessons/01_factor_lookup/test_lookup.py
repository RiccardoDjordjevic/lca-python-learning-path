"""Tests for lesson 1. You don't need to edit this file (yet!).

Run from this folder:
    pytest -v
When every test is green, the lesson is done.
"""

import pytest

from lookup import DATA_FILE, calculate, get_factor, load_factors


def test_load_factors_returns_a_dict_of_floats():
    factors = load_factors(DATA_FILE)
    assert isinstance(factors, dict)
    assert len(factors) > 20
    assert all(isinstance(value, float) for value in factors.values())


def test_steel_factor_matches_the_csv():
    factors = load_factors(DATA_FILE)
    assert factors["steel"] == pytest.approx(2.8639)


def test_get_factor_ignores_case_and_spaces():
    factors = {"steel": 2.0}
    assert get_factor(factors, "  Steel ") == 2.0


def test_calculate_multiplies_factor_by_mass():
    factors = {"steel": 2.0}
    assert calculate(factors, "steel", 5) == pytest.approx(10.0)
