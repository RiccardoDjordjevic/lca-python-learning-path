# Architecture: `lca_tool`

> GitHub renders the diagrams below automatically (they're written in [Mermaid](https://mermaid.js.org/)).

## 1. System boundary (the LCA view)

What we count and what we don't. Everything inside the dashed box is modelled; everything outside is explicitly excluded.

```mermaid
flowchart LR
    subgraph boundary["System boundary: lca_tool v0.1"]
        direction LR
        M["🏭 Materials<br/>cradle-to-gate<br/><i>kg × kg CO2e/kg</i>"]
        T["🚢 Transport<br/>factory → customer<br/><i>t × km × kg CO2e/t·km</i>"]
        U["🔌 Use<br/>electricity<br/><i>kWh × kg CO2e/kWh</i>"]
        M --> T --> U
    end
    EOL["♻️ End of life<br/>(not modelled: stretch goal)"]
    U -.-> EOL
    style EOL stroke-dasharray: 5 5
    style boundary stroke-dasharray: 8 4
```

## 2. Context (the software view)

What the system talks to.

```mermaid
flowchart LR
    user(["👤 Analyst"]) -- "recipe.json + options" --> tool["lca_tool"]
    tool -- "report (stdout)<br/>results.csv" --> user
    csv[("data/*.csv<br/>DESNZ factors")] --> tool
    api["🌐 Carbon Intensity API<br/>(optional, may fail)"] -. "gCO2/kWh" .-> tool
```

## 3. Modules and dependencies

Arrows mean "imports". Every arrow points **towards the core** (`models`, `errors`). The engine (`stages`) depends only on data types, never on the terminal, files or the network.

```mermaid
flowchart TD
    cli["cli.py<br/><i>argv, stdout, exit codes</i>"]
    recipe["recipe.py<br/><i>JSON → Product</i>"]
    factors["factors.py<br/><i>CSV → FactorDatabase</i>"]
    grid["grid.py<br/><i>HTTP → kg/kWh</i>"]
    stages["stages.py<br/><i>pure calculation engine</i>"]
    report["report.py<br/><i>Assessment → text/CSV</i>"]
    models["models.py<br/><i>dataclasses</i>"]
    errors["errors.py"]

    cli --> recipe & factors & grid & stages & report
    recipe --> models & errors
    factors --> errors
    stages --> models & factors
    report --> models
```

## 4. Interfaces (the contracts between modules)

| Producer → Consumer | Interface | Data |
|---|---|---|
| `recipe` → `stages` | `load_product(path) -> Product` | validated, immutable `Product` |
| `factors` → `stages` | `FactorDatabase.material(name) -> float`, `.transport_mode(mode) -> float`, `.electricity_kg_per_kwh` | kg CO2e per kg / per t·km / per kWh |
| `grid` → `cli` | `grid_factor_kg_per_kwh(fallback) -> (float, str)` | factor **and** where it came from |
| `stages` → `report` | `assess(product, db, grid_factor, grid_source) -> Assessment` | one `StageResult` per stage |
| everything → `cli` | raises `LCAError` subclasses | user-fixable problems |

**Units are part of the interface.** The API gives *grams* per kWh; `grid.py` converts to *kg* before anything else sees the value. Unit mix-ups at interfaces are a classic systems-engineering failure: NASA lost the [Mars Climate Orbiter](https://en.wikipedia.org/wiki/Mars_Climate_Orbiter) to one.

## 5. Data flow for one run

```mermaid
sequenceDiagram
    participant CLI as cli.main
    participant F as FactorDatabase
    participant G as grid
    participant R as recipe
    participant S as stages
    participant Rep as report
    CLI->>F: load(data_dir)
    opt --live-grid
        CLI->>G: grid_factor_kg_per_kwh(annual)
        G-->>CLI: (0.244, "live") or (0.177, "annual average")
    end
    loop each recipe file
        CLI->>R: load_product(path)
        R-->>CLI: Product
        CLI->>S: assess(product, db, factor)
        S-->>CLI: Assessment
        CLI->>Rep: format_text(assessment)
    end
    CLI->>Rep: write_csv(path, assessments)
```

## 6. Design decisions (a lightweight decision log)

| # | Decision | Why | Alternative rejected |
|---|---|---|---|
| D1 | Factors in CSV, products in JSON | CSV is tabular and spreadsheet-friendly; JSON is nested (a product has lists of legs) | One big JSON (hard to edit factors), Python dicts (needs a programmer) |
| D2 | Frozen dataclasses after validation | Typed, autocompleted, immutable results | Passing raw dicts everywhere |
| D3 | One pure function per stage | Each stage can be tested and extended alone | One big `calculate()` |
| D4 | Fallback to the annual average when the API fails | The tool stays useful offline; the report states which factor was used | Crash, or silently use a stale value |
| D5 | Transport carries the **whole product mass** on every leg | Simple and conservative for v0.1 | Per-leg payloads (future requirement) |
