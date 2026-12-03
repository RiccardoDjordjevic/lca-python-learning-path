# Lesson 5: Write your first tests

> **Design lesson: testing a pure function.**
> Tests are how you gain the confidence to change code. And they're easy to write when functions have no hidden dependencies.

## 🧱 The coding idea

Until now the tests were written for you. This time **`calc.py` is finished and you write the tests.**

Why bother testing code that "works"?

- **It proves it works**, for the cases you thought of, every time, in under a second.
- **It protects you from yourself.** Change something next month, run `pytest`, and you know at once if you broke anything.
- **It documents behaviour.** `test_unknown_material_raises` tells the next reader exactly what's supposed to happen.

### Anatomy of a test

```python
def test_normal_case():
    factors = {"steel": 2.0}                                   # Arrange: set up inputs
    result = calc.calculate_footprint("steel", 5, factors)     # Act:     call the code
    assert result == pytest.approx(10.0)                       # Assert:  check the answer
```

Rules pytest follows:

- Files named `test_*.py`, functions named `test_*`, are found automatically.
- A test **passes** if it finishes without an exception, and **fails** if an `assert` is false or something raises.

### Three tools you'll need

```python
# 1. Comparing floats: never use == directly on calculated floats
assert 0.1 + 0.2 == pytest.approx(0.3)

# 2. Checking that an error IS raised (and its message)
with pytest.raises(ValueError, match="Unknown material"):
    calc.calculate_footprint("unobtainium", 1, FACTORS)

# 3. Running one test with many inputs
@pytest.mark.parametrize(("mass", "expected"), [(1, 2.0), (10, 20.0)])
def test_many(mass, expected):
    assert calc.calculate_footprint("steel", mass, FACTORS) == pytest.approx(expected)
```

## 🛠️ What to do

Open `test_calc.py`. Each test currently calls `pytest.fail("TODO ...")`. Replace each one with a real test.

**Required:**

1. `test_normal_case`: 5 kg of steel at 2.0 → 10.0.
2. `test_edge_case_zero_mass`: 0 kg → 0, and no crash.
3. `test_error_case_unknown_material`: an unknown material raises `ValueError`, and the message contains the material's name.

**Stretch (in the same file):**

4. `test_negative_mass_is_rejected`
5. `test_many_cases_at_once`: use `@pytest.mark.parametrize` with at least 4 cases, including odd capitalisation and spaces.
6. `test_floats_need_approx`: prove to yourself that `0.1 + 0.2 != 0.3`.
7. `test_footprint_by_material_sums_repeated_lines`

```bash
cd lessons/05_first_tests
pytest -v
pytest -v -k zero          # run only tests whose name contains "zero"
pytest -x                  # stop at the first failure
```

### 🧪 Prove your tests actually test something

A test that can never fail is worthless. Try this: **break `calc.py` on purpose**, for example by changing `factors[key] * mass_kg` to `factors[key] + mass_kg`. Run `pytest`. Your tests should go red. Undo the change (`git checkout calc.py`) and they go green again.

(This idea, deliberately breaking code to check that the tests notice, is called **mutation testing**.)

## ✅ Checklist

- [ ] At least 3 real tests pass; no `pytest.fail("TODO")` left.
- [ ] Your tests use a small made-up `FACTORS` dict, not the real CSV.
- [ ] When you break `calc.py`, at least one test fails.

## 🤔 Think about it

1. Why shouldn't these tests use the real `emission_factors.csv`? What happens to them when the government publishes the 2026 factors?
2. Look back at lesson 2's `calculate_footprint`. If it had read the CSV *inside* the function, how would you test the "unknown material" case?
3. What's a good name for a test? Compare `test_1` with `test_unknown_material_raises_value_error`.

## 💡 Stretch

- Install the coverage plugin (`pip install pytest-cov`), run `pytest --cov=calc --cov-report=term-missing` and find any lines your tests never run.
- Write tests for `calc.shares` and `calc.hotspot`.

➡️ Next: **[Lesson 6: Error handling](../06_error_handling/README.md)**
