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
    assert calc.calculate_footprint("steel", 5, FACTORS) == pytest.approx(10.0)


def test_edge_case_zero_mass():
    """0 kg of anything has a zero footprint (and must not crash)."""
    assert calc.calculate_footprint("steel", 0, FACTORS) == 0


def test_error_case_unknown_material():
    """An unknown material raises ValueError with a helpful message."""
    with pytest.raises(ValueError, match="unobtainium"):
        calc.calculate_footprint("unobtainium", 1, FACTORS)


# --- Stretch goals -----------------------------------------------------------

def test_negative_mass_is_rejected():
    with pytest.raises(ValueError, match="negative"):
        calc.calculate_footprint("steel", -1, FACTORS)


@pytest.mark.parametrize(
    ("material", "mass", "expected"),
    [
        ("steel", 1, 2.0),
        ("wood", 10, 5.0),
        ("Glass", 0.5, 0.7),   # capital letter on purpose
        (" wood ", 2, 1.0),    # spaces on purpose
    ],
)
def test_many_cases_at_once(material, mass, expected):
    assert calc.calculate_footprint(material, mass, FACTORS) == pytest.approx(expected)


def test_floats_need_approx():
    """0.1 + 0.2 is not exactly 0.3 in floating point. This is why we use approx."""
    assert 0.1 + 0.2 != 0.3
    assert 0.1 + 0.2 == pytest.approx(0.3)


def test_footprint_by_material_sums_repeated_lines():
    recipe = {"materials": [{"type": "wood", "kg": 1}, {"type": "wood", "kg": 1}]}
    assert calc.footprint_by_material(recipe, FACTORS) == pytest.approx({"wood": 1.0})
