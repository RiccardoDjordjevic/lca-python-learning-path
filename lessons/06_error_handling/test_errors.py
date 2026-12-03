"""Tests for lesson 6: the unhappy paths. Run from this folder:  pytest -v"""

from pathlib import Path

import pytest

import calc
import lca_io
from errors import DataFileError, InvalidRecipeError, LCAError, UnknownMaterialError
from main import EXIT_OK, EXIT_USER_ERROR, main

PRODUCTS = Path(__file__).resolve().parents[2] / "data" / "products"
BROKEN = PRODUCTS / "broken"


def test_all_our_errors_are_lca_errors():
    for error_class in (DataFileError, InvalidRecipeError, UnknownMaterialError):
        assert issubclass(error_class, LCAError)


def test_unknown_material_error_carries_details():
    with pytest.raises(UnknownMaterialError) as caught:
        calc.calculate_footprint("unobtainium", 1, {"steel": 2.0})
    assert caught.value.material == "unobtainium"
    assert caught.value.known == ["steel"]


def test_missing_recipe_file():
    with pytest.raises(DataFileError, match="not found"):
        lca_io.load_recipe(Path("does/not/exist.json"))


def test_invalid_json_reports_the_line_number():
    with pytest.raises(DataFileError, match="line"):
        lca_io.load_recipe(BROKEN / "not_valid_json.json")


def test_missing_factor_file():
    with pytest.raises(DataFileError):
        lca_io.load_factors(Path("nope.csv"))


@pytest.mark.parametrize(
    ("filename", "expected_message"),
    [
        ("missing_kg.json", "missing 'kg'"),
        ("negative_mass.json", "cannot be negative"),
        ("mass_is_text.json", "'kg' must be a number"),
        ("no_materials.json", "'materials' must be a non-empty list"),
    ],
)
def test_broken_recipes_are_rejected(filename, expected_message):
    with pytest.raises(InvalidRecipeError, match=expected_message):
        lca_io.load_recipe(BROKEN / filename)


def test_validation_reports_every_problem_at_once():
    bad = {"name": "", "materials": [{"type": "steel"}, {"kg": -1}]}
    with pytest.raises(InvalidRecipeError) as caught:
        lca_io.validate_recipe(bad)
    message = str(caught.value)
    assert "'name'" in message
    assert "materials[0]" in message
    assert "materials[1]" in message


def test_true_is_not_a_valid_mass():
    with pytest.raises(InvalidRecipeError):
        lca_io.validate_recipe({"name": "x", "materials": [{"type": "steel", "kg": True}]})


def test_main_success_exit_code(capsys):
    assert main([str(PRODUCTS / "bicycle.json")]) == EXIT_OK
    assert "Bicycle" in capsys.readouterr().out


@pytest.mark.parametrize("filename", sorted(p.name for p in BROKEN.glob("*.json")))
def test_main_never_crashes_on_broken_files(filename, capsys):
    assert main([str(BROKEN / filename)]) == EXIT_USER_ERROR
    captured = capsys.readouterr()
    assert captured.err.startswith("Error:")
    assert "Traceback" not in captured.err
