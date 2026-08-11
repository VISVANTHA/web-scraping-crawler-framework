#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations


import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def main() -> int:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "lizard"])
    targets = [
        str(ROOT / "fixtures" / "complexity_sample.py"),
        str(REPO / "backend_python" / "src"),
        str(REPO / "frontend_python" / "src"),
    ]
    subprocess.check_call([sys.executable, "-m", "lizard", *targets])
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "radon"])
        subprocess.run([sys.executable, "-m", "radon", "cc", str(ROOT / "fixtures" / "complexity_sample.py"), "-s"])
    except Exception as exc:
        print("radon optional failed:", exc)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
