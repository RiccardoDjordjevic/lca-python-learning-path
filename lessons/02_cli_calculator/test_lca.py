"""Tests for lesson 2. Run from this folder:  pytest -v"""

import pytest

from lca import build_parser, calculate_footprint, main

FACTORS = {"steel": 2.0, "wood": 0.5}


def test_calculate_footprint_normal_case():
    assert calculate_footprint("steel", 5, FACTORS) == pytest.approx(10.0)


def test_calculate_footprint_is_case_insensitive():
    assert calculate_footprint("WOOD", 2, FACTORS) == pytest.approx(1.0)


def test_unknown_material_raises_value_error():
    with pytest.raises(ValueError, match="Unknown material"):
        calculate_footprint("unobtainium", 1, FACTORS)


def test_negative_mass_raises_value_error():
    with pytest.raises(ValueError, match="negative"):
        calculate_footprint("steel", -1, FACTORS)


def test_parser_reads_material_and_mass():
    args = build_parser().parse_args(["--material", "steel", "--mass", "5"])
    assert args.material == "steel"
    assert args.mass == 5.0


def test_main_prints_result(capsys):
    exit_code = main(["--material", "steel", "--mass", "5"])
    output = capsys.readouterr().out
    assert exit_code == 0
    assert "kg CO2e" in output


def test_main_returns_1_for_unknown_material(capsys):
    assert main(["--material", "unobtainium", "--mass", "1"]) == 1
    assert "Unknown material" in capsys.readouterr().out
