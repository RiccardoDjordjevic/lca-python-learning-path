"""REQ-03: factors come from data files with a traceable source; unknown names are errors."""

import pytest

from lca_tool.errors import DataFileError, UnknownFactorError
from lca_tool.factors import FactorDatabase


def test_req03_real_database_loads():
    db = FactorDatabase.load()
    assert db.material("steel") == pytest.approx(2.8639)
    assert db.transport_mode("truck") == pytest.approx(0.10163)
    assert db.electricity_kg_per_kwh == pytest.approx(0.177)


def test_req03_unknown_material(tiny_db):
    with pytest.raises(UnknownFactorError) as caught:
        tiny_db.material("unobtainium")
    assert caught.value.known == ["steel", "wood"]


def test_req03_unknown_transport_mode(tiny_db):
    with pytest.raises(UnknownFactorError, match="transport mode 'teleporter'"):
        tiny_db.transport_mode("teleporter")


def test_req03_missing_data_dir(tmp_path):
    with pytest.raises(DataFileError):
        FactorDatabase.load(tmp_path)
