"""Lesson 0 - check that your environment is ready.

    python scripts/check_setup.py
"""

import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ok = True


def check(label: str, passed: bool, hint: str = "") -> None:
    global ok
    ok &= passed
    print(f"  [{'OK' if passed else '!!'}] {label}" + ("" if passed else f"\n       -> {hint}"))


print("Checking your setup...\n")
check(f"Python {sys.version.split()[0]} (need 3.10+)", sys.version_info >= (3, 10),
      "install Python 3.10 or newer from https://www.python.org/downloads/")
check("running inside a virtual environment", sys.prefix != sys.base_prefix,
      "activate it: `source .venv/bin/activate` (macOS/Linux) or `.venv\\Scripts\\activate` (Windows)")
for package in ("pytest", "requests"):
    try:
        importlib.import_module(package)
        check(f"package '{package}' installed", True)
    except ImportError:
        check(f"package '{package}' installed", False, "run `pip install -r requirements.txt`")
for name in ("emission_factors.csv", "transport_factors.csv", "energy_factors.csv"):
    check(f"data/{name} present", (ROOT / "data" / name).exists(), "did the clone finish? try `git status`")

print("\nAll good: head to lessons/01_factor_lookup!" if ok else "\nFix the items marked !! and run again.")
sys.exit(0 if ok else 1)
