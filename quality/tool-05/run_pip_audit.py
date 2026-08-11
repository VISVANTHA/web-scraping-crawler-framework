#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations


import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> int:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pip-audit>=2.7.0"])
    req = ROOT / "fixtures" / "requirements.txt"
    completed = subprocess.run([sys.executable, "-m", "pip_audit", "-r", str(req), "--format", "json"])
    # Findings expected; treat as PASS when command executed
    return 0 if completed.returncode in (0, 1) else completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
