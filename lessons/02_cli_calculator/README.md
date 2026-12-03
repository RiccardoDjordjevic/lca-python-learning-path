# Lesson 2: A tiny CLI calculator

> **Design lesson: a clean function signature is your first "API".**
> `main()` is glue. Real logic lives in small functions with clear inputs and outputs.

## 🎯 Goal

```bash
python lca.py --material steel --mass 5
# 5 kg of steel = 14.32 kg CO2e

python lca.py --list
python lca.py --help
python lca.py --material unobtainium --mass 1
# Error: Unknown material 'unobtainium'. Known materials: aggregates, aluminium, ...
```

## 🧱 The coding idea

An **API** (Application Programming Interface) is a promise about how to use a piece of code: *give me these inputs, I'll give you this output, or raise this error.* The simplest API is a function signature:

```python
def calculate_footprint(material: str, mass_kg: float, factors: dict[str, float]) -> float:
```

Read it like a contract:

- **Inputs:** a material name, a mass in kg, a factor table.
- **Output:** a float (kg CO2e).
- **Errors:** `ValueError` if the material is unknown or the mass is negative (written in the docstring).
- **No surprises:** it doesn't print, read files, or touch global variables. That makes it a **pure function**.

`main()` is the opposite: it's the *messy edge* of the program, where the outside world (command-line text, the screen) meets your clean logic. Keep it thin:

```
main():
    1. parse arguments   ->  build_parser().parse_args(argv)
    2. call the logic    ->  calculate_footprint(...)
    3. show the result   ->  print(...)
```

## 🛠️ What to do

Open `lca.py` and complete the `TODO`s.

1. **`calculate_footprint`**
   - Normalise the name (`strip` + `lower`).
   - If it's not in `factors`, `raise ValueError(...)` with a message that **lists the known materials**. Error messages should help the user fix the problem.
   - If `mass_kg < 0`, raise `ValueError` with the word "negative" in the message.
   - Otherwise return factor × mass.
2. **`build_parser`**: use `argparse` to add `--material` (text), `--mass` (`type=float`) and `--list` (`action="store_true"`). Write a `help=` text for each: it shows up in `--help` for free.
3. **`main`**
   - If `--list`: print every material and its factor, return `0`.
   - Call `calculate_footprint` inside `try/except ValueError`: print the error and `return 1`.
   - Otherwise print the result and `return 0`.

```bash
cd lessons/02_cli_calculator
pytest -v
python lca.py --material aluminium --mass 1.5
python lca.py --material steel --mass 5; echo "exit code: $?"
```

## 🔍 Things to notice

- **`main(argv=None)`**: when `argv` is `None`, argparse reads the real command line. Tests pass a list instead: `main(["--material", "steel", "--mass", "5"])`. One function, two callers, no hacks.
- **`raise SystemExit(main())`** turns the returned number into the program's **exit code** (remember `echo $?` from lesson 0).
- **`capsys`** in the tests is a pytest *fixture* that captures what your code prints, so the test can check it.

## ✅ Checklist

- [ ] All tests pass.
- [ ] `calculate_footprint` has no `print` and no `open`.
- [ ] `main` contains no maths.
- [ ] `python lca.py --help` shows a useful description for every option.

## 🤔 Think about it

1. The task description suggested `calculate_footprint(material, mass_kg)`, with no `factors`. Why did we add a third parameter? What would the function need to do without it, and how would that make testing harder?
2. Why should `main` *return* an exit code instead of calling `sys.exit()` itself? *(Hint: look at how the tests call `main`.)*
3. What happens with `--mass five`? Who produced that error message: you or argparse?

## 💡 Stretch

- Add `--unit` with choices `kg`, `g`, `t` (`choices=[...]` in argparse) and convert to kg before calculating. Where should the conversion live: in `main` or in a new pure function? Write a test for it.
- Make unknown-material errors suggest the closest name ("did you mean *aluminium*?") using `difflib.get_close_matches`.

➡️ Next: **[Lesson 3: Product "recipe" config](../03_recipe_config/README.md)**
