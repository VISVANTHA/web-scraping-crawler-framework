#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations


import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def main() -> int:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "beniget"])
    subprocess.check_call([sys.executable, "-m", "beniget", "def_use_analysis.py"], cwd=str(ROOT / "fixtures"))
    target = REPO / "backend_python" / "src" / "backend" / "processor.py"
    subprocess.run([sys.executable, "-m", "beniget", str(target)])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
