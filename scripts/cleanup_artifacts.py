#!/usr/bin/env python3
"""Remove accidental nested clone dirs from all 20 branches."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRANCHES = [
    "Python_FE3.9_BE3.10",
    "Python_FE3.9_BE3.11",
    "Python_FE3.9_BE3.12",
    "Python_FE3.9_BE3.13",
    "Python_FE3.10_BE3.9",
    "Python_FE3.10_BE3.11",
    "Python_FE3.10_BE3.12",
    "Python_FE3.10_BE3.13",
    "Python_FE3.11_BE3.9",
    "Python_FE3.11_BE3.10",
    "Python_FE3.11_BE3.12",
    "Python_FE3.11_BE3.13",
    "Python_FE3.12_BE3.9",
    "Python_FE3.12_BE3.10",
    "Python_FE3.12_BE3.11",
    "Python_FE3.12_BE3.13",
    "Python_FE3.13_BE3.9",
    "Python_FE3.13_BE3.10",
    "Python_FE3.13_BE3.11",
    "Python_FE3.13_BE3.12",
]


def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, cwd=str(ROOT), check=True)


def main() -> int:
    ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for line in ("_repo_inspect/", "py39/", "py3.*/"):
        if line not in ignore:
            ignore += "\n" + line + "\n"
    (ROOT / ".gitignore").write_text(ignore, encoding="utf-8", newline="\n")

    for branch in BRANCHES:
        run(["git", "checkout", branch])
        # refresh gitignore on branch
        (ROOT / ".gitignore").write_text(ignore, encoding="utf-8", newline="\n")
        for name in ("_repo_inspect", "py39"):
            path = ROOT / name
            if path.exists():
                # Remove from index if present
                subprocess.run(["git", "rm", "-rf", "--cached", name], cwd=str(ROOT))
                # Delete from disk
                if path.is_dir():
                    import shutil

                    shutil.rmtree(path, ignore_errors=True)
        run(["git", "add", ".gitignore"])
        # stage deletions
        subprocess.run(["git", "add", "-u"], cwd=str(ROOT))
        staged = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=str(ROOT))
        if staged.returncode != 0:
            run(["git", "commit", "-m", "Remove nested inspection clones; ignore local probe dirs"])

    print("Cleanup complete on {0} branches".format(len(BRANCHES)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
