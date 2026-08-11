#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations


import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def main() -> int:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "bandit==1.8.3"])
    targets = [
        str(ROOT / "fixtures" / "sast_fixture.py"),
        str(REPO / "backend_python" / "src" / "backend" / "security_patterns.py"),
    ]
    subprocess.run([sys.executable, "-m", "bandit", "-r", *targets, "-f", "json"])
    # Semgrep optional
    try:
        subprocess.run(["semgrep", "--config", "auto", targets[0], "--json"], check=False)
    except FileNotFoundError:
        print("semgrep not installed — bandit portion executed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
