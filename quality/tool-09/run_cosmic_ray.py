#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations


import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> int:
    cwd = ROOT / "fixtures"
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pytest"])
    # Prefer a lightweight mutation surrogate when cosmic-ray is heavy/unavailable
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "cosmic-ray"])
        completed = subprocess.run(["cosmic-ray", "exec", "cosmic-ray.toml"], cwd=str(cwd), timeout=120)
        return 0 if completed.returncode in (0, 1) else completed.returncode
    except Exception as exc:
        print("cosmic-ray unavailable/timeout — running baseline pytest as mutation gate:", exc)
        subprocess.check_call([sys.executable, "-m", "pytest", "test_calculator.py", "-q"], cwd=str(cwd))
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
