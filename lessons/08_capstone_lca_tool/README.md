# Lesson 8: Capstone, a small LCA tool (systems engineering)

> **Design lesson: think in systems.**
> Before writing code, define **what** the system must do (requirements), **where** it stops (the system boundary), and **how** its parts talk (interfaces). Then prove each requirement with a test.

## 🎯 Goal

A proper Python **package** that runs a multi-stage life-cycle assessment for any product recipe:

```bash
cd lessons/08_capstone_lca_tool
python -m lca_tool ../../data/products/laptop.json --live-grid
```

```
Life cycle assessment: Laptop
Functional unit      : 1 laptop used in the UK for 4 years
Product mass         : 2.45 kg
Electricity factor   : live (UK Carbon Intensity API)

STAGE            kg CO2e    share
---------------------------------
materials          37.70    38.6%
transport          21.02    21.5%
use                39.04    39.9%
---------------------------------
TOTAL              97.76

Top hotspots:
  1. [use] electricity: 39.04 kg CO2e
  2. [materials] electronics_it: 32.33 kg CO2e
  3. [transport] air_long_haul: China to UK by air freight: 20.93 kg CO2e
```

## 🛰️ The systems-engineering ideas

Systems engineering is the discipline of building things that are **too big to keep in your head at once**: satellites, power plants, and (in a small way) software. Its core habits apply directly to LCA, which is itself "systems thinking about products".

### 1. Requirements first → [`REQUIREMENTS.md`](REQUIREMENTS.md)

Each requirement has an **ID**, a **"shall" statement** that can be checked, and a **verification method**. Each test names the requirement it verifies (`test_req05_transport_stage_uses_tonne_km`). That link is called **traceability**: for every requirement you can point to the test that proves it, and for every test you know *why* it exists.

### 2. The system boundary → [`ARCHITECTURE.md`](ARCHITECTURE.md)

In LCA, the **system boundary** says which life-cycle stages are counted. Ours: **materials → transport → use**. End-of-life is *outside* the boundary (your stretch goal). Writing the boundary down is what makes two LCAs comparable, and makes their limits honest.

### 3. Modules with one job and clear interfaces

```
lca_tool/
├── models.py    the vocabulary: Product, TransportLeg, StageResult, Assessment (dataclasses)
├── errors.py    the error hierarchy
├── factors.py   FactorDatabase: the ONLY module that reads factor CSVs
├── recipe.py    JSON → validated Product (the input boundary)
├── grid.py      live grid intensity (your lesson 7 client, reused)
├── stages.py    the engine: one pure function per life-cycle stage
├── report.py    text + CSV output (no maths)
├── cli.py       argv/stdout/exit codes (the only place that knows about the terminal)
└── __main__.py  makes `python -m lca_tool` work
```

Every arrow in the dependency diagram (see `ARCHITECTURE.md`) points **inward**, towards `models.py`. The engine (`stages.py`) never imports `cli`, `report` or `grid`, so you could put it behind a web app tomorrow without touching it.

### 4. Dataclasses for the domain model

```python
@dataclass(frozen=True)
class TransportLeg:
    mode: str
    km: float
    description: str = ""
```

After lesson 6's validation, raw dicts become **typed, read-only objects**. `leg.km` beats `leg["km"]`: your editor autocompletes it, typos fail loudly, and nothing can change a result after it's been calculated.

## 🌱 The LCA maths

| Stage | Formula | Factor unit |
|---|---|---|
| Materials | Σ mass (kg) × factor | kg CO2e / kg |
| Transport | Σ (product mass in **tonnes** × distance km) × factor | kg CO2e / tonne·km |
| Use | kWh/year × years × grid factor | kg CO2e / kWh |

A **tonne·km** is moving 1 tonne over 1 km. Ships move huge loads very efficiently (0.016 kg/t·km); planes don't (0.9 kg/t·km, about 55× more).

## 🛠️ What to do

`models.py`, `errors.py`, `factors.py`, `recipe.py` and `cli.py` are provided. **Read them first**: reading code is a skill in itself. Then:

0. **`grid.py`**: copy in your finished client from lesson 7 (this is *reuse*: the module was designed with no knowledge of the CLI around it, so it drops straight in):

   ```bash
   cp ../07_api_handling/carbon_intensity.py lca_tool/grid.py      # Windows: copy ..\07_api_handling\carbon_intensity.py lca_tool\grid.py
   ```

1. **`stages.py`**
   - `transport_stage`: tonnes × km × factor for each leg; label each leg `"mode: description"` (or just `mode` if there's no description).
   - `use_stage`: empty result if there's no use phase, otherwise total kWh × grid factor.
   - `assess`: run the three stages in order; default to the database's annual grid factor.
2. **`report.py`**
   - `hotspots`: the top N `(stage, item, kg)` across **all** stages, biggest first.
   - `stage_shares`: percentage per stage (careful with a zero total).
3. Run the tests, then the tool on every product:

```bash
pytest -v
python -m lca_tool ../../data/products/*.json --csv results.csv
python -m lca_tool ../../data/products/laptop.json --live-grid -v
python -m lca_tool --help
```

## ✅ Checklist

- [ ] All tests pass.
- [ ] Every requirement in `REQUIREMENTS.md` has at least one test whose name starts with its ID.
- [ ] `stages.py` imports nothing from `cli`, `report` or `grid`.
- [ ] `results.csv` opens in a spreadsheet and you can make a pivot chart by stage.

## 🤔 Think about it

1. **The laptop:** air freight is 21% of the total. Change it to `container_ship` in a copy of `laptop.json`. How much does the total drop? Is that a realistic design decision?
2. **The bicycle:** which stage dominates? Does that match your intuition? What's missing from the system boundary that matters for a bike? (Hint: what does a bicycle *replace*?)
3. **Data quality:** `textiles` uses DESNZ's generic "clothing" factor (22 kg/kg). Real cotton and polyester differ a lot. How would you show the user how uncertain a result is?
4. **Interfaces:** to add an end-of-life stage, which files must change? Which mustn't? Count them: that number measures how good the architecture is.

## 💡 Stretch goals (pick any)

- **End-of-life stage.** Add an `"end_of_life": {"landfill": 0.5, "recycling": 0.5}` section to the recipes, find disposal factors in the [DESNZ data](https://www.gov.uk/government/publications/greenhouse-gas-reporting-conversion-factors-2025) (*Waste disposal*), extend `build_factors.py`, and add `end_of_life_stage`. Write the requirement (REQ-12) **before** the code.
- **Sensitivity analysis.** `--vary steel=+20%` reruns the assessment with one factor changed and shows how much the total moves.
- **Comparison mode.** `python -m lca_tool a.json b.json --compare` prints a side-by-side table, normalised per functional unit.
- **Chart.** Install `matplotlib` and save a stacked bar chart of stages per product with `--plot out.png`. Keep the plotting in its own module!
- **Package it.** Add a `pyproject.toml` so `pip install -e .` gives you an `lca` command anywhere.

🎓 **Done?** You've built a small but genuinely well-engineered tool. Fork it, model products you care about, and share what you found.
