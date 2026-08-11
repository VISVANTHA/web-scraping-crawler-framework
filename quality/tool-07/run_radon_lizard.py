#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import shutil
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
    lizard = shutil.which("lizard") or shutil.which("lizard.exe")
    if lizard:
        completed = subprocess.run([lizard, *targets])
    else:
        completed = subprocess.run([sys.executable, "-m", "lizard", *targets])
    # lizard exits non-zero when thresholds are exceeded; findings still mean the tool ran
    if completed.returncode not in (0, 1):
        return completed.returncode

    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "radon"])
        subprocess.run(
            [sys.executable, "-m", "radon", "cc", str(ROOT / "fixtures" / "complexity_sample.py"), "-s"]
        )
    except Exception as exc:  # noqa: BLE001
        print("radon optional failed:", exc)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
