#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations


import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
PY_VERSION = (REPO / ".python-version-fe").read_text(encoding="utf-8").strip()


def main() -> int:
    target = ROOT / "fixtures" / "lint_violations.py"
    project_targets = [
        str(REPO / "frontend_python" / "src"),
        str(REPO / "backend_python" / "src"),
    ]
    if shutil.which("pylint") is None:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pylint==4.0.6"])
    cmd = [sys.executable, "-m", "pylint", str(target), "--py-version=" + PY_VERSION, "--output-format=json"]
    subprocess.run(cmd, cwd=str(ROOT))  # non-zero expected when violations exist
    subprocess.run([sys.executable, "-m", "pylint", *project_targets, "--py-version=" + PY_VERSION, "--exit-zero"], cwd=str(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
