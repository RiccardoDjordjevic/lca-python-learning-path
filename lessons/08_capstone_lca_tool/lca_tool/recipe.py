"""Turning a JSON recipe into a validated Product. "Validate at the boundary."""

from __future__ import annotations

import json
from numbers import Real
from pathlib import Path

from lca_tool.errors import DataFileError, InvalidRecipeError
from lca_tool.models import MaterialInput, Product, TransportLeg, UsePhase


def load_product(path: Path) -> Product:
    try:
        with open(path, encoding="utf-8") as handle:
            raw = json.load(handle)
    except FileNotFoundError as error:
        raise DataFileError(f"Recipe file not found: {path}") from error
    except json.JSONDecodeError as error:
        raise DataFileError(
            f"{path} is not valid JSON (line {error.lineno}, column {error.colno}): {error.msg}"
        ) from error
    return parse_product(raw)


def _is_number(value: object) -> bool:
    return isinstance(value, Real) and not isinstance(value, bool)


def _check_number(problems: list[str], where: str, value: object) -> None:
    if value is None:
        problems.append(f"{where} is missing")
    elif not _is_number(value):
        problems.append(f"{where} must be a number, got {value!r}")
    elif value < 0:
        problems.append(f"{where} cannot be negative, got {value}")


def parse_product(raw: object) -> Product:
    """Validate a decoded JSON value and build a Product. Lists every problem at once."""
    if not isinstance(raw, dict):
        raise InvalidRecipeError("A recipe must be a JSON object: { ... }")
    problems: list[str] = []

    name = raw.get("name")
    if not isinstance(name, str) or not name.strip():
        problems.append("'name' must be a non-empty string")

    raw_materials = raw.get("materials")
    if not isinstance(raw_materials, list) or not raw_materials:
        problems.append("'materials' must be a non-empty list")
        raw_materials = []
    for i, line in enumerate(raw_materials):
        if not isinstance(line, dict) or not isinstance(line.get("type"), str):
            problems.append(f"materials[{i}] needs a 'type' string")
            continue
        _check_number(problems, f"materials[{i}].kg", line.get("kg"))

    raw_transport = raw.get("transport", [])
    if not isinstance(raw_transport, list):
        problems.append("'transport' must be a list")
        raw_transport = []
    for i, leg in enumerate(raw_transport):
        if not isinstance(leg, dict) or not isinstance(leg.get("mode"), str):
            problems.append(f"transport[{i}] needs a 'mode' string")
            continue
        _check_number(problems, f"transport[{i}].km", leg.get("km"))

    raw_use = raw.get("use_phase")
    if raw_use is not None:
        if not isinstance(raw_use, dict):
            problems.append("'use_phase' must be an object")
        else:
            _check_number(problems, "use_phase.kwh_per_year", raw_use.get("kwh_per_year"))
            _check_number(problems, "use_phase.years", raw_use.get("years"))

    if problems:
        raise InvalidRecipeError("Invalid recipe:\n  - " + "\n  - ".join(problems))

    return Product(
        name=name.strip(),
        functional_unit=str(raw.get("functional_unit", "")),
        materials=tuple(MaterialInput(m["type"], float(m["kg"])) for m in raw_materials),
        transport=tuple(
            TransportLeg(t["mode"], float(t["km"]), str(t.get("description", "")))
            for t in raw_transport
        ),
        use_phase=(
            UsePhase(float(raw_use["kwh_per_year"]), float(raw_use["years"])) if raw_use else None
        ),
    )
