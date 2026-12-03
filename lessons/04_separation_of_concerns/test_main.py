"""Tests for the glue code in main.py."""

from main import format_report, main

from lca_io import REPO_ROOT


def test_format_report_contains_total_and_hotspot():
    report = format_report("Chair", {"steel": 3.0, "wood": 1.0})
    assert "Chair" in report
    assert "TOTAL" in report
    assert "Hotspot: steel" in report


def test_main_writes_csv(tmp_path, capsys):
    out = tmp_path / "bike.csv"
    assert main([str(REPO_ROOT / "data" / "products" / "bicycle.json"), "--csv", str(out)]) == 0
    assert out.exists()
    assert "Bicycle" in capsys.readouterr().out
