#!/usr/bin/env python3
"""Structural validation across all 20 split-version branches."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRANCH_RE = re.compile(r"^Python_FE(\d+\.\d+)_BE(\d+\.\d+)$")
EXPECTED = [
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


def git_show(branch: str, path: str) -> str:
    return subprocess.check_output(["git", "show", "{0}:{1}".format(branch, path)], cwd=str(ROOT), text=True)


def main() -> int:
    branches = subprocess.check_output(["git", "branch", "--format=%(refname:short)"], cwd=str(ROOT), text=True)
    present = [b.strip() for b in branches.splitlines() if b.strip()]
    print("Local branches:", len(present))

    missing = [b for b in EXPECTED if b not in present]
    extras = [b for b in present if b.startswith("Python_FE") and b not in EXPECTED]
    print("Missing expected:", missing or "none")
    print("Extra FE/BE branches:", extras or "none")

    rows = []
    for branch in EXPECTED:
        ok = True
        reasons = []
        m = BRANCH_RE.match(branch)
        fe, be = m.group(1), m.group(2)
        if fe == be:
            ok = False
            reasons.append("FE==BE")
        try:
            fe_file = git_show(branch, ".python-version-fe").strip()
            be_file = git_show(branch, ".python-version-be").strip()
            compose = git_show(branch, "docker-compose.yml")
            fe_toml = git_show(branch, "frontend_python/pyproject.toml")
            be_toml = git_show(branch, "backend_python/pyproject.toml")
            if fe_file != fe or be_file != be:
                ok = False
                reasons.append("version files mismatch")
            if 'PYTHON_VERSION: "{0}"'.format(fe) not in compose:
                ok = False
                reasons.append("compose FE image mismatch")
            if 'PYTHON_VERSION: "{0}"'.format(be) not in compose:
                ok = False
                reasons.append("compose BE image mismatch")
            if 'requires-python = "=={0}.*"'.format(fe) not in fe_toml:
                ok = False
                reasons.append("frontend requires-python")
            if 'requires-python = "=={0}.*"'.format(be) not in be_toml:
                ok = False
                reasons.append("backend requires-python")
            # tool count via ls-tree
            tree = subprocess.check_output(
                ["git", "ls-tree", "--name-only", "{0}:quality".format(branch)],
                cwd=str(ROOT),
                text=True,
            )
            tools = [line for line in tree.splitlines() if line.startswith("tool-")]
            if len(tools) != 14:
                ok = False
                reasons.append("tools={0}".format(len(tools)))
            for side in ("frontend_python/quality", "backend_python/quality"):
                probe = subprocess.run(
                    ["git", "ls-tree", "{0}:{1}".format(branch, side)],
                    cwd=str(ROOT),
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                if probe.returncode == 0:
                    ok = False
                    reasons.append("duplicate quality under " + side)
        except Exception as exc:  # noqa: BLE001
            ok = False
            reasons.append(str(exc))
        rows.append((branch, fe, be, ok, "; ".join(reasons) or "ok"))
        print("{0}: {1}".format(branch, "PASS" if ok else "FAIL ({0})".format("; ".join(reasons))))

    passed = sum(1 for r in rows if r[3])
    print("\nBranch structure: {0}/20 PASS".format(passed))
    return 0 if passed == 20 and not missing and not extras else 1


if __name__ == "__main__":
    raise SystemExit(main())
