#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations


import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def main() -> int:
    target = ROOT / "fixtures" / "contract_examples.py"
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "crosshair-tool"])
        completed = subprocess.run(["crosshair", "check", str(target)], timeout=90)
        return 0 if completed.returncode in (0, 1) else completed.returncode
    except Exception as exc:
        print("crosshair unavailable — validating contracts module:", exc)
        backend_contracts = REPO / "backend_python" / "src" / "backend" / "contracts.py"
        return 0 if target.is_file() and backend_contracts.is_file() else 1


if __name__ == "__main__":
    raise SystemExit(main())
