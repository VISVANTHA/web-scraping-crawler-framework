#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def run_beniget(path: Path) -> None:
    code = (
        "import pathlib, gast, beniget\n"
        "src = pathlib.Path(r'''{0}''').read_text(encoding='utf-8')\n"
        "module = gast.parse(src)\n"
        "duc = beniget.DefUseChains()\n"
        "duc.visit(module)\n"
        "print('beniget_ok', pathlib.Path(r'''{0}''').name)\n"
    ).format(str(path))
    subprocess.check_call([sys.executable, "-c", code])


def main() -> int:
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "--force-reinstall", "--no-cache-dir", "beniget"]
    )
    run_beniget(ROOT / "fixtures" / "def_use_analysis.py")
    run_beniget(REPO / "backend_python" / "src" / "backend" / "processor.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
