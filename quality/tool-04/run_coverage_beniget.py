#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run_beniget(path: Path) -> None:
    code = (
        "import pathlib, gast, beniget\n"
        "src = pathlib.Path(r'''{0}''').read_text(encoding='utf-8')\n"
        "module = gast.parse(src)\n"
        "duc = beniget.DefUseChains()\n"
        "duc.visit(module)\n"
        "print('beniget_ok', pathlib.Path(r'''{0}''').name, 'chains', len(getattr(duc, 'locals', {{}}) or {{}}))\n"
    ).format(str(path))
    subprocess.check_call([sys.executable, "-c", code])


def main() -> int:
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "--force-reinstall", "--no-cache-dir", "coverage", "pytest", "beniget"]
    )
    cwd = ROOT / "fixtures"
    env = dict(**__import__("os").environ)
    env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    subprocess.check_call(
        [sys.executable, "-m", "coverage", "run", "-m", "pytest", "test_calculator.py"],
        cwd=str(cwd),
        env=env,
    )
    subprocess.check_call([sys.executable, "-m", "coverage", "report", "-m"], cwd=str(cwd))
    run_beniget(cwd / "combined_analysis.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
