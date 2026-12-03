# This (almost empty) file tells pytest that this folder is the project root,
# so `import lca_tool` works inside tests/. Shared test fixtures go here too.

import pytest

from lca_tool.factors import FactorDatabase


@pytest.fixture
def tiny_db() -> FactorDatabase:
    """A small, made-up factor database with round numbers that are easy to check by hand."""
    return FactorDatabase(
        materials={"steel": 2.0, "wood": 0.5},
        transport={"truck": 0.1, "container_ship": 0.01},
        electricity_kg_per_kwh=0.2,
    )
