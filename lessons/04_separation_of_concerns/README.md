# Lesson 4: Split I/O from calculation

> **Design lesson: separation of concerns (the simplest version).**
> Once I/O and logic live in different files, your logic becomes easy to test and reuse.

## 🧱 The coding idea

**I/O** (input/output) is anything that talks to the outside world: files, the screen, the keyboard, the network, the clock. I/O is *slow*, it *fails* in surprising ways, and it is *awkward to test*. Logic (maths, decisions) is the opposite: fast, predictable, easy to test.

So we put them in different places:

```
               ┌──────────────┐
  files  <───> │  lca_io.py   │   reads/writes files. NO maths.
               └──────┬───────┘
                      │ plain Python values (dicts, floats)
               ┌──────▼───────┐
               │   main.py    │   glue: wires the other two together
               └──────┬───────┘
                      │ plain Python values
               ┌──────▼───────┐
               │   calc.py    │   pure functions. NO open(), NO print().
               └──────────────┘
```

A quick way to check the separation: **`calc.py` should not import `csv`, `json`, `pathlib`, `os` or `sys`.** If it needs them, something is in the wrong place.

> ⚠️ **Why `lca_io.py` and not `io.py`?** Python already has a standard-library module called `io`. A file named `io.py` in your folder would *shadow* it: any library doing `import io` would get your file and break in baffling ways. **Never name your files after standard-library modules** (`io`, `csv`, `json`, `math`, `random`, `test`, …).

## 🛠️ What to do

The three files are mostly written. Complete the `TODO`s:

1. **`calc.py`**
   - `shares(breakdown)`: each material's percentage of the total. Watch out for **division by zero** when the total is 0.
   - `hotspot(breakdown)`: the material with the largest footprint. Hint: `max(breakdown, key=breakdown.get)`. Raise `ValueError` if the breakdown is empty.
2. **`lca_io.py`**
   - `write_breakdown_csv(path, breakdown)`: write a header row `material,kg_co2e`, then one row per material (use `csv.writer`).
3. **`main.py`**
   - `format_report(...)` returns a **string**; it doesn't print. Fill in the lines for each material.

```bash
cd lessons/04_separation_of_concerns
pytest -v
python main.py ../../data/products/bicycle.json
python main.py ../../data/products/bicycle.json --csv bicycle.out.csv
cat bicycle.out.csv
```

## 🔍 Things to notice

- **`test_calc.py` needs no files at all.** It passes small dicts straight in. These tests run in milliseconds and never break because someone moved a file.
- **`test_lca_io.py` uses `tmp_path`**, a pytest fixture that gives each test a fresh, empty temporary folder, so tests never touch your real data.
- **`format_report` returns a string instead of printing.** "Build the text" (testable) is separate from "show the text" (I/O).

## ✅ Checklist

- [ ] All tests pass.
- [ ] `calc.py` imports nothing from the standard library's I/O modules.
- [ ] `lca_io.py` contains no arithmetic.
- [ ] `main.py` is short and reads like a story: load → calculate → report → save.

## 🤔 Think about it

1. Suppose that next month the factors come from a web API instead of a CSV. Which file(s) would change? Which wouldn't?
2. Suppose you need a web page instead of a terminal report. Which file(s) would change?
3. Now open [`scripts/build_factors.py`](../../scripts/build_factors.py), the script that built our data from the government spreadsheet. Can you spot the I/O functions and the pure ones?

## 💡 Stretch

- Add a `--json` option that writes the breakdown as JSON. Which file does the new function go in?
- Add `calc.compare(breakdown_a, breakdown_b)` that returns the difference per material between two products.

➡️ Next: **[Lesson 5: Write your first tests](../05_first_tests/README.md)**
