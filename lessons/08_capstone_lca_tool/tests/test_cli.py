"""REQ-10, REQ-11: the command line works end-to-end and degrades gracefully."""

import requests

from lca_tool import grid
from lca_tool.cli import EXIT_OK, EXIT_USER_ERROR, main
from lca_tool.factors import DEFAULT_DATA_DIR

PRODUCTS = DEFAULT_DATA_DIR / "products"


def test_req10_runs_every_product_and_writes_csv(tmp_path, capsys):
    out = tmp_path / "all.csv"
    paths = [str(p) for p in sorted(PRODUCTS.glob("*.json"))]
    assert main([*paths, "--csv", str(out)]) == EXIT_OK
    text = capsys.readouterr().out
    assert "Laptop" in text and "Bicycle" in text and "T-shirt" in text
    assert out.exists()


def test_req10_broken_recipe_gives_friendly_error(capsys):
    assert main([str(PRODUCTS / "broken" / "unknown_material.json")]) == EXIT_USER_ERROR
    assert capsys.readouterr().err.startswith("Error: Unknown material")


def test_req11_live_grid_falls_back_when_offline(monkeypatch, capsys):
    def offline(*args, **kwargs):
        raise requests.ConnectionError("no internet in this test")

    monkeypatch.setattr(requests.Session, "get", offline)
    monkeypatch.setattr(grid.time, "sleep", lambda s: None)
    assert main([str(PRODUCTS / "laptop.json"), "--live-grid"]) == EXIT_OK
    assert "annual average" in capsys.readouterr().out
