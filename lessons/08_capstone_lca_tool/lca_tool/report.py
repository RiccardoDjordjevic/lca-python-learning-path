"""Presenting results: text for humans, CSV for spreadsheets. No maths here, only formatting."""

from __future__ import annotations

import csv
from pathlib import Path

from lca_tool.models import Assessment


def hotspots(assessment: Assessment, top: int = 3) -> list[tuple[str, str, float]]:
    """The `top` biggest single contributors across ALL stages.

    Returns a list of (stage, item, kg CO2e), biggest first.
    """
    items = [
        (stage.stage, item, value)
        for stage in assessment.stages
        for item, value in stage.details.items()
    ]
    return sorted(items, key=lambda row: row[2], reverse=True)[:top]


def stage_shares(assessment: Assessment) -> dict[str, float]:
    """Percentage of the total for each stage (0 for all if the total is 0)."""
    total = assessment.total_kg_co2e
    return {
        s.stage: (s.kg_co2e / total * 100 if total else 0.0) for s in assessment.stages
    }


def format_text(assessment: Assessment) -> str:
    product = assessment.product
    shares = stage_shares(assessment)
    lines = [
        f"Life cycle assessment: {product.name}",
        f"Functional unit      : {product.functional_unit or '(not specified)'}",
        f"Product mass         : {product.mass_kg:.2f} kg",
        f"Electricity factor   : {assessment.grid_source}",
        "",
        f"{'STAGE':<12}{'kg CO2e':>12}{'share':>9}",
        "-" * 33,
    ]
    for stage in assessment.stages:
        lines.append(f"{stage.stage:<12}{stage.kg_co2e:>12.2f}{shares[stage.stage]:>8.1f}%")
    lines += ["-" * 33, f"{'TOTAL':<12}{assessment.total_kg_co2e:>12.2f}", "", "Top hotspots:"]
    for rank, (stage, item, value) in enumerate(hotspots(assessment), start=1):
        lines.append(f"  {rank}. [{stage}] {item}: {value:.2f} kg CO2e")
    return "\n".join(lines)


def write_csv(path: Path, assessments: list[Assessment]) -> None:
    """One row per (product, stage, item): easy to pivot in a spreadsheet."""
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["product", "stage", "item", "kg_co2e"])
        for assessment in assessments:
            for stage in assessment.stages:
                for item, value in stage.details.items():
                    writer.writerow([assessment.product.name, stage.stage, item, round(value, 4)])
