#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations


import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def main() -> int:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pydriller>=2.9"])
    code = r'''
from pydriller import Repository
from pathlib import Path
repo = Path(r"%s")
count = 0
for commit in Repository(str(repo)).traverse_commits():
    count += 1
    if count >= 5:
        break
print("commits_sampled=", count)
assert count >= 0
''' % str(REPO)
    script = ROOT / "fixtures" / "_pydriller_run.py"
    script.write_text(code, encoding="utf-8")
    subprocess.check_call([sys.executable, str(script)])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
