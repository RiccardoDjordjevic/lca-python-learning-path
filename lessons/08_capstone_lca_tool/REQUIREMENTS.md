# Requirements: `lca_tool` v0.1

Each requirement has an ID, a testable **"shall"** statement, and the way it is verified.
Tests carry the requirement ID in their name (`test_req05_...`), so you can find them with:

```bash
pytest -v -k req05
```

| ID | Requirement | Rationale | Verified by |
|---|---|---|---|
| **REQ-01** | The tool **shall** read a product description (name, functional unit, materials, optional transport legs, optional use phase) from a JSON file. | Products are data, not code (lesson 3). | `tests/test_recipe.py::test_req01_*` |
| **REQ-02** | The tool **shall** reject an invalid recipe *before* any calculation, reporting **all** problems in a single message. | Fail early and clearly (lesson 6). | `tests/test_recipe.py::test_req02_*` |
| **REQ-03** | Emission factors **shall** be loaded from the CSV files in `data/`, each traceable to a published source; an unknown material or transport mode **shall** raise an error that lists the valid names. | Every number must be traceable; no silent zeros. | `tests/test_factors.py::test_req03_*` |
| **REQ-04** | The materials stage **shall** equal Σ mass (kg) × material factor (kg CO2e/kg), summing repeated materials. | Cradle-to-gate emissions. | `tests/test_stages.py::test_req04_*` |
| **REQ-05** | The transport stage **shall** equal Σ product mass (t) × distance (km) × mode factor (kg CO2e/t·km), reported per leg. | Distribution emissions. | `tests/test_stages.py::test_req05_*` |
| **REQ-06** | The use stage **shall** equal kWh/year × years × grid factor (kg CO2e/kWh), and be zero when no use phase is given. | Use-phase electricity. | `tests/test_stages.py::test_req06_*` |
| **REQ-07** | An assessment **shall** contain the stages *materials, transport, use* in that order, and use the annual-average grid factor unless another is supplied. | Defined, repeatable system boundary. | `tests/test_stages.py::test_req07_*` |
| **REQ-08** | The report **shall** show each stage's total and share (%), the overall total, and the top 3 hotspots across all stages. | Hotspots drive design decisions. | `tests/test_report.py::test_req08_*` |
| **REQ-09** | The tool **shall** optionally export one CSV row per (product, stage, item). | Results must be reusable in other tools. | `tests/test_report.py::test_req09_*` |
| **REQ-10** | The CLI **shall** accept one or more recipe files, exit with code 0 on success and 1 on a user error, with a one-line message and no traceback. | Scriptable and friendly (lessons 2 and 6). | `tests/test_cli.py::test_req10_*` |
| **REQ-11** | With `--live-grid`, the tool **shall** use the live GB grid intensity, and **shall** fall back to the annual average (and say so) when the API is unavailable. | Graceful degradation (lesson 7). | `tests/test_cli.py::test_req11_*` |

## Out of scope for v0.1 (the system boundary)

- End-of-life (disposal, recycling): **not** modelled. See the stretch goal REQ-12.
- Manufacturing energy beyond what's in the cradle-to-gate material factors.
- Impact categories other than climate change (GWP100, kg CO2e).
- Uncertainty ranges: all factors are treated as exact.

## How to add a requirement

1. Add a row here **first**, with a new ID (REQ-12, …) and a "shall" statement you can test.
2. Write a failing test named `test_req12_...`.
3. Write the code until it passes.
4. Update `ARCHITECTURE.md` if a module or interface changed.
