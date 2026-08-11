#!/usr/bin/env python3
"""Build/package the backend application into build/dist."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "build" / "dist"


def main() -> int:
    print("=== Backend Build ===")
    print("Python: {0}".format(sys.version.replace("\n", " ")))

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True, exist_ok=True)

    for name in ("src", "pyproject.toml"):
        src = ROOT / name
        dest = DIST / name
        if src.is_dir():
            shutil.copytree(src, dest)
        elif src.is_file():
            shutil.copy2(src, dest)

    # Optional wheel build when build module is available
    try:
        import build as _build  # noqa: F401
        import subprocess

        subprocess.check_call(
            [sys.executable, "-m", "build", "--wheel", "--outdir", str(DIST / "wheels")],
            cwd=str(ROOT),
        )
    except Exception as exc:  # noqa: BLE001
        print("Wheel build skipped: {0}".format(exc))

    marker = DIST / "BUILD_OK.txt"
    marker.write_text(
        "backend build ok\npython={0}\n".format(sys.version.split()[0]),
        encoding="utf-8",
    )

    sys.path.insert(0, str(DIST / "src"))
    from backend.api import app  # noqa: F401

    print("Backend packaged at: {0}".format(DIST))
    print("BACKEND_BUILD=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
