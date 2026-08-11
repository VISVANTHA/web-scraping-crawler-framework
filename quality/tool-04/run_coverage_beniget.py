#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations


import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> int:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "coverage", "pytest", "beniget"])
    cwd = ROOT / "fixtures"
    subprocess.check_call([sys.executable, "-m", "coverage", "run", "-m", "pytest", "test_calculator.py"], cwd=str(cwd))
    subprocess.check_call([sys.executable, "-m", "coverage", "report", "-m"], cwd=str(cwd))
    subprocess.check_call([sys.executable, "-m", "beniget", "combined_analysis.py"], cwd=str(cwd))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
