"""Run every lesson's tests, each in its own folder, and print a progress board.

    python scripts/run_all_tests.py

Each lesson is run in a separate process because lessons reuse module names
(calc.py, lca_io.py, ...), and Python caches modules by name: running them
all in one process would mix them up.
"""

import subprocess
import sys
from pathlib import Path

LESSONS = Path(__file__).resolve().parents[1] / "lessons"

failed = 0
for lesson in sorted(p for p in LESSONS.iterdir() if p.is_dir() and p.name[:2].isdigit()):
    if not any(lesson.rglob("test_*.py")):
        print(f"  ----  {lesson.name}  (no tests)")
        continue
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider"],
        cwd=lesson, capture_output=True, text=True,
    )
    summary = (result.stdout.strip().splitlines() or ["?"])[-1]
    passed = result.returncode == 0
    failed += not passed
    print(f"  {'PASS' if passed else 'TODO'}  {lesson.name:<30} {summary}")

print("\nEverything is green!" if not failed else f"\n{failed} lesson(s) still to finish.")
sys.exit(1 if failed else 0)
