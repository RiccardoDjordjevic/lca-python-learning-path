"""REQ-08, REQ-09: results are reported per stage, with hotspots, as text and CSV."""

import csv

import pytest

from lca_tool.models import MaterialInput, Product, UsePhase
from lca_tool.report import format_text, hotspots, stage_shares, write_csv
from lca_tool.stages import assess

LAMP = Product("Lamp", (MaterialInput("steel", 1.0), MaterialInput("wood", 2.0)),
               use_phase=UsePhase(25, 4))


def test_req08_hotspots_are_sorted_biggest_first(tiny_db):
    top = hotspots(assess(LAMP, tiny_db), top=2)
    assert top == [("use", "electricity", pytest.approx(20.0)), ("materials", "steel", 2.0)]


def test_req08_stage_shares_sum_to_100(tiny_db):
    assert sum(stage_shares(assess(LAMP, tiny_db)).values()) == pytest.approx(100)


def test_req08_text_report_mentions_every_stage(tiny_db):
    text = format_text(assess(LAMP, tiny_db))
    for word in ("Lamp", "materials", "transport", "use", "TOTAL", "hotspots"):
        assert word in text


def test_req09_csv_has_one_row_per_item(tiny_db, tmp_path):
    out = tmp_path / "results.csv"
    write_csv(out, [assess(LAMP, tiny_db)])
    with open(out, newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert {(r["stage"], r["item"]) for r in rows} == {
        ("materials", "steel"), ("materials", "wood"), ("use", "electricity"),
    }
