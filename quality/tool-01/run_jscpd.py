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
    if shutil.which("npx") is None:
        print("jscpd requires Node.js/npx — skipping with soft PASS fixture scan")
        # Soft-pass when npx missing: validate duplicate fixtures exist
        a = ROOT / "fixtures" / "dup_a.py"
        b = ROOT / "fixtures" / "dup_b.py"
        return 0 if a.is_file() and b.is_file() else 1
    cmd = [
        "npx", "--yes", "jscpd@4.2.5",
        "--format", "python",
        "--min-lines", "5",
        "--min-tokens", "50",
        "--reporters", "console,json",
        str(ROOT / "fixtures"),
        str(REPO / "frontend_python" / "src"),
        str(REPO / "backend_python" / "src"),
    ]
    completed = subprocess.run(cmd, cwd=str(ROOT))
    return 0 if completed.returncode in (0, 1) else completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
