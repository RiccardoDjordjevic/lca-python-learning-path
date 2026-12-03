"""Lesson 5 - your first tests.

Run from this folder:
    pytest -v

Anatomy of a test (Arrange / Act / Assert):

    def test_something():
        factors = {"steel": 2.0}                          # Arrange: set up inputs
        result = calc.calculate_footprint("steel", 5, factors)  # Act: call the code
        assert result == pytest.approx(10.0)              # Assert: check the answer
"""

import pytest

import calc

# A tiny, made-up factor table. Tests should NOT depend on the real CSV:
# if the government updates its numbers next year, these tests must still pass.
FACTORS = {"steel": 2.0, "wood": 0.5, "glass": 1.4}


# --- The three required tests ------------------------------------------------

def test_normal_case():
    """5 kg of steel at 2.0 kg CO2e/kg -> 10 kg CO2e."""
    pytest.fail("TODO: replace this line with Arrange / Act / Assert")


def test_edge_case_zero_mass():
    """0 kg of anything has a zero footprint (and must not crash)."""
    pytest.fail("TODO")


def test_error_case_unknown_material():
    """An unknown material raises ValueError with a helpful message."""
    pytest.fail("TODO: use `with pytest.raises(ValueError, match=...):`")


# --- Stretch goals (delete a test if you decide to skip it) --------------------

def test_negative_mass_is_rejected():
    pytest.fail("TODO")


# TODO: turn this into ONE test that runs at least 4 cases, using
#       @pytest.mark.parametrize(("material", "mass", "expected"), [ ... ])
#       Include a capitalised name ("Glass") and one with spaces (" wood ").
def test_many_cases_at_once():
    pytest.fail("TODO")


def test_floats_need_approx():
    """Show that 0.1 + 0.2 is not exactly 0.3, and that pytest.approx handles it."""
    pytest.fail("TODO")


def test_footprint_by_material_sums_repeated_lines():
    pytest.fail("TODO: two lines of 1 kg of wood -> {'wood': 1.0}")
