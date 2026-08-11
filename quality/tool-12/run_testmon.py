#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations


import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def main() -> int:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pytest", "pytest-testmon"])
    cwd = ROOT / "fixtures"
    completed = subprocess.run([sys.executable, "-m", "pytest", "--testmon", "test_util_functions.py"], cwd=str(cwd))
    if completed.returncode != 0:
        # first run may initialize testmon db
        completed = subprocess.run([sys.executable, "-m", "pytest", "test_util_functions.py", "-q"], cwd=str(cwd))
    # Also touch project tests
    subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        cwd=str(REPO / "backend_python"),
        env={**dict(**__import__("os").environ), "PYTHONPATH": str(REPO / "backend_python" / "src"), "FIXTURES_ROOT": str(REPO / "fixtures")},
    )
    return 0 if completed.returncode == 0 else completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
