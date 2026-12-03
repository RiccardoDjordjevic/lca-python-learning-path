# Lesson 6: Error handling

> **Design lesson: fail clearly, at the boundary.**
> Check input once, where it enters the program. Turn low-level errors into messages a human can act on. Let real bugs crash loudly.

## 🎯 Goal

Every file in [`data/products/broken/`](../../data/products/broken) should give a **one-line, friendly error** and exit code `1`, never a traceback:

```bash
python main.py ../../data/products/broken/not_valid_json.json
# Error: ../../data/products/broken/not_valid_json.json is not valid JSON (line 3, column 1): Expecting value

python main.py ../../data/products/broken/missing_kg.json
# Error: Invalid recipe:
#   - materials[0] is missing 'kg' (the mass in kilograms)

python main.py ../../data/products/broken/unknown_material.json; echo "exit code: $?"
# Error: Unknown material 'unobtainium'. Run with --list to see the 29 known materials.
# exit code: 1
```

## 🧱 The coding ideas

### 1. Two kinds of errors

| | **User errors** (expected) | **Bugs** (unexpected) |
|---|---|---|
| Examples | file not found, bad JSON, unknown material | `TypeError`, `AttributeError`, typo in your code |
| Who fixes it? | the user, by changing their input | the developer |
| What to show | a short, clear message | the full traceback (it helps debugging) |

So: **catch user errors, and let bugs crash.** Never write `except Exception: pass`. It hides bugs and turns them into mysteries.

### 2. Your own exception hierarchy (`errors.py`)

```
Exception
└── LCAError                  ← main() catches only this
    ├── DataFileError         ← missing/unreadable/malformed file
    ├── InvalidRecipeError    ← valid JSON, but not a valid product
    └── UnknownMaterialError  ← no factor for this material
```

One base class means `main()` needs a single `except LCAError`, and adding a new error type later needs no change in `main()`.

### 3. Translate, don't leak

Low-level errors speak "computer". Catch them at the boundary and re-raise in "human":

```python
try:
    recipe = json.load(handle)
except json.JSONDecodeError as error:
    raise DataFileError(f"{path} is not valid JSON (line {error.lineno}) ...") from error
```

`from error` keeps the original attached, so you can still see it with `--verbose`.

### 4. Validate at the boundary

`validate_recipe()` checks the recipe **once**, right after loading. After that, `calc.py` can trust the data and stay simple. And it reports **every** problem at once: nobody likes fixing errors one at a time.

### 5. Logging instead of `print` for diagnostics

```python
log = logging.getLogger(__name__)
log.debug("Loaded %d factors", len(factors))   # shown only with --verbose
log.warning("...")                             # shown by default
```

Results go to **stdout**, logs and errors go to **stderr**, so `python main.py x.json > result.txt` gives you a clean results file.

## 🛠️ What to do

1. **`errors.py`**: make `UnknownMaterialError` store `material` and `known`, and build a helpful message.
2. **`lca_io.py`**
   - In `load_factors` and `load_recipe`, catch `FileNotFoundError`, `json.JSONDecodeError` (and `KeyError`/`ValueError` for the CSV) and re-raise as `DataFileError`.
   - Complete `validate_recipe`: collect **all** problems in a list, then raise one `InvalidRecipeError`. Check:
     - `name` is a non-empty string
     - `materials` is a non-empty list
     - each line has a string `type` and a numeric, non-negative `kg`
     - ⚠️ `True` is not a mass! In Python `isinstance(True, int)` is `True`, so exclude `bool` explicitly.
3. **`main.py`**: wrap `run(...)` in `try/except LCAError`, print `Error: ...` to **stderr** and return `EXIT_USER_ERROR`.

```bash
cd lessons/06_error_handling
pytest -v
for f in ../../data/products/broken/*.json; do python main.py "$f"; done
python main.py ../../data/products/broken/not_valid_json.json --verbose
```

## ✅ Checklist

- [ ] All tests pass.
- [ ] No traceback for any file in `broken/`.
- [ ] There's no bare `except:` or `except Exception:` anywhere.
- [ ] A real bug still shows a traceback. Try adding `1/0` in `run()`, then remove it.

## 🤔 Think about it

1. `unknown_material.json` passes `validate_recipe` but fails later in `calc`. Should validation check material names too? What would it need, and what's the cost?
2. Why exit code `1` for user errors and `2` for bad command-line arguments? Who might care about the difference?
3. Look at `test_main_never_crashes_on_broken_files`. It runs **all** files in `broken/`, so if you add a new broken file it's tested automatically. Add one!

## 💡 Stretch

- Make `UnknownMaterialError` suggest close matches with `difflib.get_close_matches`.
- Add a `--strict` flag that also warns (via `log.warning`) when a recipe has keys the program doesn't know, e.g. a typo like `"materails"`.

➡️ Next: **[Lesson 7: Calling a web API](../07_api_handling/README.md)**
