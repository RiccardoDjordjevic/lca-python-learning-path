# LCA × Python: a learning path

**Learn to write clean, tested, robust Python by building a real Life Cycle Assessment (LCA) carbon-footprint tool, one small step at a time.**

This course is for Python beginners: you know what a variable, a loop and a function are, and that's enough. Across nine short lessons you grow a five-line script into a small, well-structured command-line tool. It reads official UK government emission factors, models products as data files, calls a live web API for grid carbon intensity, handles bad input gracefully, and is covered by tests.

Along the way you practise the habits that separate scripts from software:

| Skill | Where you practise it |
|---|---|
| 🖥️ **Terminal use**: navigating, running scripts, exit codes, pipes | Lesson 0, then every lesson |
| 🧱 **Good coding practices**: pure functions, naming, type hints, docstrings | Lessons 1–4 |
| 🧪 **Testing** with `pytest`: arrange/act/assert, fixtures, parametrize, fakes | Lessons 1–8 (you write your own from lesson 5) |
| 🚨 **Error handling**: custom exceptions, validation, logging, exit codes | Lesson 6 |
| 🌐 **API handling**: timeouts, status codes, retries, fallbacks, dependency injection | Lesson 7 |
| 🛰️ **Systems engineering**: requirements, system boundaries, interfaces, traceability | Lesson 8 |
| 🌱 **LCA concepts**: emission factors, functional unit, life-cycle stages, hotspots | All of it |

---

## The learning path

| # | Lesson | Design lesson | You build |
|---|---|---|---|
| 0 | [Terminal, Git & setup](lessons/00_terminal_and_setup/README.md) | Your tools are part of the job | A working environment |
| 1 | [Emission factor lookup](lessons/01_factor_lookup/README.md) | **Separate data from logic** | `load_factors()` + `calculate()` from a CSV |
| 2 | [A tiny CLI calculator](lessons/02_cli_calculator/README.md) | **A function signature is an API** | `python lca.py --material steel --mass 5` |
| 3 | [Product "recipe" config](lessons/03_recipe_config/README.md) | **Configuration vs code** | A generic engine fed by JSON product files |
| 4 | [Split I/O from calculation](lessons/04_separation_of_concerns/README.md) | **Separation of concerns** | `lca_io.py` + `calc.py` + `main.py` |
| 5 | [Write your first tests](lessons/05_first_tests/README.md) | **Testing pure functions** | Your own `pytest` suite |
| 6 | [Error handling](lessons/06_error_handling/README.md) | **Fail clearly, at the boundary** | Custom exceptions, validation, logging |
| 7 | [Calling a web API](lessons/07_api_handling/README.md) | **Never trust the network** | A robust client for the live UK grid API |
| 8 | [Capstone: an LCA tool](lessons/08_capstone_lca_tool/README.md) | **Systems engineering** | A multi-stage LCA package with requirements & architecture docs |

Plan on roughly 1–3 hours per lesson. Each one builds on the ideas (not necessarily the files) of the one before.

---

## 🚀 Getting started: clone the repo

> New to the terminal? Read **[Lesson 0](lessons/00_terminal_and_setup/README.md)** first. It explains every command below.

### 1. Install the prerequisites

- **Python 3.10 or newer**: <https://www.python.org/downloads/>. Check with `python3 --version` (macOS/Linux) or `python --version` (Windows).
- **Git**: <https://git-scm.com/downloads>. Check with `git --version`.
- A code editor. [VS Code](https://code.visualstudio.com/) with the Python extension is a good free choice.

### 2. Get your own copy

**Option A: fork it (recommended).** You get your own copy on GitHub, so you can push your progress and show it off.

1. Click **Fork** at the top right of this page (you need a free GitHub account).
2. Clone **your fork** (replace `YOUR-USERNAME`):

```bash
git clone https://github.com/YOUR-USERNAME/lca-python-learning-path.git
cd lca-python-learning-path
```

**Option B: just clone it.** Quickest; your work stays on your computer.

```bash
git clone https://github.com/RiccardoDjordjevic/lca-python-learning-path.git
cd lca-python-learning-path
```

**No Git?** Click the green **Code** button → **Download ZIP**, unzip it, and open a terminal in that folder. (You'll miss out on the Git practice and the `solutions` branch, though.)

### 3. Create a virtual environment and install the packages

A *virtual environment* is a private box of packages for this project only, so it can't break (or be broken by) anything else on your computer.

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

> If PowerShell refuses to run the activate script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and try again.

Your prompt now starts with `(.venv)`. **Activate it every time you open a new terminal** for this project.

### 4. Check your setup

```bash
python scripts/check_setup.py
```

Everything should be `[OK]`. Then open [`lessons/01_factor_lookup/README.md`](lessons/01_factor_lookup/README.md) and start.

---

## 🧭 How each lesson works

Every lesson folder contains:

- **`README.md`**: the goal, the concept, step-by-step instructions, and questions to think about.
- **Starter code** with `TODO` comments. This is where you write code.
- **Tests (`test_*.py`)**. They fail at first. **Your job is to make them pass.**

The loop is always the same:

```bash
cd lessons/01_factor_lookup     # go to the lesson
pytest -v                       # see what's failing (red)
# ... edit the code ...
pytest -v                       # again, until everything is green ✅
python lookup.py                # try your program for real
```

Check your progress across all lessons at any time, from the repo root:

```bash
python scripts/run_all_tests.py
```

### Stuck? Peek at the solutions

Reference solutions live on a separate Git branch called **`solutions`**. Try for at least 20 minutes before looking: struggling is where the learning happens.

```bash
git fetch origin                                   # make sure you have the branch
git diff main origin/solutions -- lessons/01_factor_lookup   # see ONLY the answer for lesson 1
git show origin/solutions:lessons/01_factor_lookup/lookup.py  # print one solution file
```

You can also switch the GitHub page's branch selector from `main` to `solutions` and browse.

### Save your progress (practise Git!)

```bash
git checkout -b my-work          # once: your own branch, so main stays clean
git add lessons/01_factor_lookup
git commit -m "Finish lesson 1: factor lookup"
git push -u origin my-work       # only if you forked (Option A)
```

---

## 📊 The data

All emission factors come from free, openly licensed, official sources:

| File | What | Unit | Source |
|---|---|---|---|
| [`data/emission_factors.csv`](data/emission_factors.csv) | 29 materials (steel, aluminium, plastics, glass, textiles, electronics…) | kg CO2e per kg | UK DESNZ GHG Conversion Factors 2025, *Material use: primary material production* |
| [`data/transport_factors.csv`](data/transport_factors.csv) | Freight: truck, van, rail, container ship, air | kg CO2e per tonne·km | UK DESNZ GHG Conversion Factors 2025, *Freighting goods* |
| [`data/energy_factors.csv`](data/energy_factors.csv) | UK grid electricity (annual average) | kg CO2e per kWh | UK DESNZ GHG Conversion Factors 2025, *UK electricity* |
| [`data/products/*.json`](data/products) | Example products: T-shirt, bicycle, laptop (+ deliberately broken files) | n/a | Illustrative bills of materials written for this course |
| Live API (lesson 7) | Real-time GB grid carbon intensity | gCO2 per kWh | [Carbon Intensity API](https://carbonintensity.org.uk/) by National Energy System Operator (NESO) |

- **Source:** [UK Government GHG Conversion Factors for Company Reporting 2025](https://www.gov.uk/government/publications/greenhouse-gas-reporting-conversion-factors-2025), published by the Department for Energy Security and Net Zero (DESNZ). Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
- **Reproducible:** [`scripts/build_factors.py`](scripts/build_factors.py) downloads the official spreadsheet and regenerates the CSVs. Read it after lesson 4.
- **Honest caveats:** these are generic, UK-focused, secondary factors. Some names are proxies (e.g. `steel` is DESNZ's "steel cans" factor, `textiles` is "clothing"). They're great for learning and for rough screening, **not** for a published, ISO 14040/44-compliant LCA. Thinking critically about data quality is part of the course.

---

## 🗂️ Repository layout

```
lca-python-learning-path/
├── README.md                ← you are here
├── requirements.txt         ← Python packages to install
├── data/                    ← emission factors (CSV) and product recipes (JSON)
│   ├── products/            ← tshirt.json, bicycle.json, laptop.json
│   │   └── broken/          ← invalid recipes for practising error handling
│   └── raw/                 ← downloaded source spreadsheet (git-ignored)
├── docs/
│   └── GLOSSARY.md          ← LCA and programming terms, in plain words
├── lessons/
│   ├── 00_terminal_and_setup/
│   ├── 01_factor_lookup/
│   ├── ...
│   └── 08_capstone_lca_tool/
└── scripts/
    ├── check_setup.py       ← lesson 0: is my environment OK?
    ├── run_all_tests.py     ← progress board across all lessons
    └── build_factors.py     ← rebuilds data/*.csv from the official source
```

---

## 🛠️ Troubleshooting

| Problem | Fix |
|---|---|
| `python: command not found` | On macOS/Linux use `python3`. On Windows, reinstall Python and tick **"Add Python to PATH"**. |
| `ModuleNotFoundError: No module named 'pytest'` | Your virtual environment isn't active. Run `source .venv/bin/activate` (or the Windows equivalent). |
| `check_setup.py` says "not in a virtual environment" even though `(.venv)` is showing | A shell **alias** is overriding `python`. Run `type python`: if it says "aliased to …", use `.venv/bin/python` explicitly or remove the alias from `~/.zshrc` / `~/.bashrc`. |
| `ModuleNotFoundError: No module named 'lookup'` (or `calc`, …) | Run `pytest` from **inside** the lesson folder: `cd lessons/01_factor_lookup`. |
| `FileNotFoundError: ... emission_factors.csv` | Don't move the lesson files. Paths are built relative to the repo. |
| Tests in lesson 7 are slow or fail | They shouldn't touch the internet. Check you didn't remove the fake `session=` arguments. |
| Everything is red and you don't know why | Read the **last** lines of the error first, then scroll up to the first line that mentions *your* file. |

---

## 🤝 Contributing

Found a bug, a confusing explanation, or have an idea for a lesson? Open an issue or a pull request. Improvements to explanations are just as valuable as code.

## 📄 Licence

Code and lesson text: [MIT](LICENSE). Emission factor data: © Crown copyright, [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
