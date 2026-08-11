#!/usr/bin/env python3
"""Build/package the frontend application into build/dist."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "build" / "dist"


def main() -> int:
    print("=== Frontend Build ===")
    print("Python: {0}".format(sys.version.replace("\n", " ")))

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True, exist_ok=True)

    for name in ("src", "templates", "static", "pyproject.toml"):
        src = ROOT / name
        dest = DIST / name
        if src.is_dir():
            shutil.copytree(src, dest)
        elif src.is_file():
            shutil.copy2(src, dest)

    marker = DIST / "BUILD_OK.txt"
    marker.write_text(
        "frontend build ok\npython={0}\n".format(sys.version.split()[0]),
        encoding="utf-8",
    )

    # Validate importability from packaged layout
    sys.path.insert(0, str(DIST / "src"))
    import frontend  # noqa: F401

    print("Frontend packaged at: {0}".format(DIST))
    print("FRONTEND_BUILD=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
