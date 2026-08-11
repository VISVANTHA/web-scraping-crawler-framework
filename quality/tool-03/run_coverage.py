#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations


import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def main() -> int:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "coverage", "pytest"])
    env_cwd = ROOT / "fixtures"
    subprocess.check_call([sys.executable, "-m", "coverage", "run", "-m", "pytest", "test_calculator.py"], cwd=str(env_cwd))
    subprocess.check_call([sys.executable, "-m", "coverage", "report", "-m"], cwd=str(env_cwd))
    # Also cover project tests lightly when packages installed
    for side in ("frontend_python", "backend_python"):
        side_dir = REPO / side
        if (side_dir / "tests").is_dir():
            subprocess.run(
                [sys.executable, "-m", "pytest", "-q"],
                cwd=str(side_dir),
                env={**dict(**__import__("os").environ), "PYTHONPATH": str(side_dir / "src"), "FIXTURES_ROOT": str(REPO / "fixtures")},
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
