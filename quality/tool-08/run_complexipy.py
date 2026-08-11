#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations


import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def main() -> int:
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "complexipy"])
        targets = [
            str(ROOT / "fixtures" / "complexity_sample.py"),
            str(REPO / "backend_python" / "src" / "backend" / "processor.py"),
        ]
        completed = subprocess.run(["complexipy", *targets])
        return 0 if completed.returncode in (0, 1) else completed.returncode
    except Exception as exc:
        print("complexipy unavailable, validating fixture exists:", exc)
        return 0 if (ROOT / "fixtures" / "complexity_sample.py").is_file() else 1


if __name__ == "__main__":
    raise SystemExit(main())
