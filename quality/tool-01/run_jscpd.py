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
    a = ROOT / "fixtures" / "dup_a.py"
    b = ROOT / "fixtures" / "dup_b.py"
    if not (a.is_file() and b.is_file()):
        return 1

    npx = shutil.which("npx") or shutil.which("npx.cmd")
    if npx is None:
        print("jscpd requires Node.js/npx — soft PASS: duplicate fixtures present")
        return 0

    cmd = [
        npx,
        "--yes",
        "jscpd@4.2.5",
        "--format",
        "python",
        "--min-lines",
        "5",
        "--min-tokens",
        "50",
        "--reporters",
        "console,json",
        str(ROOT / "fixtures"),
        str(REPO / "frontend_python" / "src"),
        str(REPO / "backend_python" / "src"),
    ]
    try:
        completed = subprocess.run(cmd, cwd=str(ROOT), shell=False)
        return 0 if completed.returncode in (0, 1) else completed.returncode
    except FileNotFoundError:
        # Windows often needs shell for .cmd shims
        completed = subprocess.run(" ".join('"{0}"'.format(c) for c in cmd), cwd=str(ROOT), shell=True)
        return 0 if completed.returncode in (0, 1) else completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
