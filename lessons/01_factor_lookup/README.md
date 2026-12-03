# Lesson 1: Emission factor lookup (CSV → function)

> **Design lesson: separate data from logic.**
> Loading data and doing calculations are two different jobs. Give each one its own function.

## 🌱 The LCA idea: emission factors

An **emission factor** converts an amount of *activity* into an amount of *greenhouse gas*:

```
emissions (kg CO2e) = activity amount (kg of steel) × emission factor (kg CO2e per kg of steel)
```

*CO2e* ("CO2 equivalent") puts all greenhouse gases (CO2, methane, N2O, …) on one scale by how much warming they cause compared with CO2.

Our factors are in [`data/emission_factors.csv`](../../data/emission_factors.csv), from the UK government's 2025 conversion factors. They are **cradle-to-gate**: they cover everything from extracting raw materials up to the factory gate, but not transport to you, use, or disposal. (You add those stages in lesson 8.)

```bash
head -4 ../../data/emission_factors.csv
```

```
material,category,kg_co2e_per_kg,source_name,source
steel,metal,2.8639,Metal: steel cans,UK DESNZ GHG Conversion Factors 2025 (OGL v3.0)
aluminium,metal,9.1159,Metal: aluminium cans and foil (excl. forming),UK DESNZ ...
```

## 🧱 The coding idea

A beginner would write something like this:

```python
# 😬 everything tangled together
for row in open("emission_factors.csv"):
    if "steel" in row:
        print(float(row.split(",")[2]) * 5)
```

It works, once. But you can't reuse the maths without the file, you can't test it without the file, and the file is re-read every time. Instead we'll write **three small functions, each with one job**:

| Function | Its only job | Knows about files? | Knows about CO2 maths? |
|---|---|---|---|
| `load_factors(path)` | CSV → `dict` | ✅ | ❌ |
| `get_factor(factors, material)` | look up one value | ❌ | ❌ |
| `calculate(factors, material, mass_kg)` | factor × mass | ❌ | ✅ |

The CSV is loaded **once**, into a dictionary, and then passed to the functions that need it.

## 🛠️ What to do

Open `lookup.py` and complete the three `TODO`s.

1. **`load_factors(path)`**
   - Open the file with `open(path, newline="", encoding="utf-8")` inside a `with` block (it closes the file for you).
   - Use `csv.DictReader`: each row becomes a dict like `{"material": "steel", "kg_co2e_per_kg": "2.8639", ...}`.
   - ⚠️ CSV values are always **strings**. Convert with `float(...)`.
   - Return a dict: `{"steel": 2.8639, "aluminium": 9.1159, ...}`.
2. **`get_factor(factors, material)`**: return the value for `material`. Make it forgiving: `"  Steel "` should work too (look up `.strip()` and `.lower()`).
3. **`calculate(factors, material, mass_kg)`**: use `get_factor` (don't repeat yourself!) and multiply.

Then run:

```bash
cd lessons/01_factor_lookup
pytest -v          # make all 4 tests green
python lookup.py   # see it work
```

Expected output (roughly):

```
Loaded 29 emission factors from emission_factors.csv
5 kg of steel      ->    14.32 kg CO2e
5 kg of aluminium  ->    45.58 kg CO2e
5 kg of wood       ->     1.35 kg CO2e
```

## 🔍 Things to notice

- **`DATA_FILE` is built from `__file__`**, the location of `lookup.py` itself. So the program works no matter which folder you run it from. Try `cd ../.. && python lessons/01_factor_lookup/lookup.py`.
- **`if __name__ == "__main__":`** That block runs only when you execute the file directly, not when the tests `import lookup`. Without it, importing your module would print things and do work.
- **Type hints** like `-> dict[str, float]` don't change how the code runs. They document intent, and your editor uses them to catch mistakes.

## ✅ Checklist

- [ ] All tests pass (`pytest -v`).
- [ ] `load_factors` contains no maths; `calculate` contains no file access.
- [ ] `calculate` calls `get_factor` rather than doing its own lookup.

## 🤔 Think about it

1. What happens if you call `calculate(factors, "unobtainium", 1)`? Is that error message helpful to a user? (Lesson 2 fixes this.)
2. Why pass `factors` as an argument instead of using a global variable that `get_factor` reads? *(Hint: how would you test `get_factor` with fake numbers?)*
3. Aluminium's factor is over 3× steel's. Does that mean an aluminium bike is always worse for the climate than a steel one? What information is missing?

## 💡 Stretch

- Add `list_materials(factors) -> list[str]` that returns the names sorted alphabetically.
- Change `load_factors` so it also skips blank lines in the CSV without crashing.

➡️ Next: **[Lesson 2: A tiny CLI calculator](../02_cli_calculator/README.md)**
