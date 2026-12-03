import pytest

from grid import load_annual_grid_factor, main, use_phase_emissions


def test_annual_factor_from_csv():
    assert load_annual_grid_factor() == pytest.approx(0.177)


def test_use_phase_emissions():
    assert use_phase_emissions(100, 0.2) == pytest.approx(20)


def test_negative_kwh_rejected():
    with pytest.raises(ValueError):
        use_phase_emissions(-1, 0.2)


def test_offline_mode_needs_no_network(capsys):
    assert main(["--kwh", "40", "--offline"]) == 0
    assert "Annual average" in capsys.readouterr().out
