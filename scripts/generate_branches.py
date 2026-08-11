#!/usr/bin/env python3
"""Create exactly 20 Python_FE*_BE* branches with version-specific patches."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

VERSIONS = ["3.9", "3.10", "3.11", "3.12", "3.13"]
PAIRS = [(fe, be) for fe in VERSIONS for be in VERSIONS if fe != be]
assert len(PAIRS) == 20


def run(cmd, check=True):
    print("+", " ".join(cmd))
    return subprocess.run(cmd, cwd=str(ROOT), check=check)


def replace_in_file(path: Path, replacements):
    text = path.read_text(encoding="utf-8")
    for old, new in replacements:
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8", newline="\n")


def patch_versions(fe: str, be: str, previous_fe: str, previous_be: str) -> None:
    branch = "Python_FE{0}_BE{1}".format(fe, be)
    prev_branch = "Python_FE{0}_BE{1}".format(previous_fe, previous_be)

    (ROOT / ".python-version-fe").write_text(fe + "\n", encoding="utf-8")
    (ROOT / ".python-version-be").write_text(be + "\n", encoding="utf-8")

    files = [
        ROOT / "README.md",
        ROOT / "ARCHITECTURE.txt",
        ROOT / "docker-compose.yml",
        ROOT / "frontend_python" / "pyproject.toml",
        ROOT / "backend_python" / "pyproject.toml",
        ROOT / "frontend_python" / "Dockerfile",
        ROOT / "backend_python" / "Dockerfile",
    ]

    # Use token-safe replacements based on previous values in the working tree
    replacements = [
        (prev_branch, branch),
        ("Frontend Python:** `{0}`".format(previous_fe), "Frontend Python:** `{0}`".format(fe)),
        ("Backend Python:** `{0}`".format(previous_be), "Backend Python:** `{0}`".format(be)),
        ("Frontend:\nPython {0}".format(previous_fe), "Frontend:\nPython {0}".format(fe)),
        ("Backend:\nPython {0}".format(previous_be), "Backend:\nPython {0}".format(be)),
        ('PYTHON_VERSION: "{0}"'.format(previous_fe), 'PYTHON_VERSION: "{0}"'.format(fe)),
        ('PYTHON_VERSION: "{0}"'.format(previous_be), 'PYTHON_VERSION: "{0}"'.format(be)),
        ("FRONTEND_PYTHON: \"{0}\"".format(previous_fe), "FRONTEND_PYTHON: \"{0}\"".format(fe)),
        ("BACKEND_PYTHON: \"{0}\"".format(previous_be), "BACKEND_PYTHON: \"{0}\"".format(be)),
        ('requires-python = "=={0}.*"'.format(previous_fe), 'requires-python = "=={0}.*"'.format(fe)),
        ('requires-python = "=={0}.*"'.format(previous_be), 'requires-python = "=={0}.*"'.format(be)),
        ("ARG PYTHON_VERSION={0}".format(previous_fe), "ARG PYTHON_VERSION={0}".format(fe)),
        ("ARG PYTHON_VERSION={0}".format(previous_be), "ARG PYTHON_VERSION={0}".format(be)),
        ("py -{0}".format(previous_fe), "py -{0}".format(fe)),
        ("py -{0}".format(previous_be), "py -{0}".format(be)),
    ]

    # docker-compose has FE and BE in specific service blocks; rewrite whole compose for safety
    compose = """# Version pair: FE={fe} BE={be} (patched per branch)
services:
  backend:
    build:
      context: .
      dockerfile: backend_python/Dockerfile
      args:
        PYTHON_VERSION: "{be}"
    environment:
      BRANCH_NAME: {branch}
      FRONTEND_PYTHON: "{fe}"
      BACKEND_PYTHON: "{be}"
      BACKEND_HOST: "0.0.0.0"
      BACKEND_PORT: "8090"
      FIXTURES_ROOT: /fixtures
    ports:
      - "8090:8090"
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8090/health')"]
      interval: 5s
      timeout: 3s
      retries: 10

  frontend:
    build:
      context: .
      dockerfile: frontend_python/Dockerfile
      args:
        PYTHON_VERSION: "{fe}"
    environment:
      BRANCH_NAME: {branch}
      FRONTEND_PYTHON: "{fe}"
      BACKEND_PYTHON: "{be}"
      BACKEND_URL: http://backend:8090
      FRONTEND_HOST: "0.0.0.0"
      FRONTEND_PORT: "8080"
    ports:
      - "8080:8080"
    depends_on:
      backend:
        condition: service_healthy
""".format(
        fe=fe, be=be, branch=branch
    )
    (ROOT / "docker-compose.yml").write_text(compose, encoding="utf-8", newline="\n")

    arch = """Project:
Web Scraping / Crawler Framework

Branch:
{branch}

Frontend:
Python {fe}

Backend:
Python {be}

Build:
Frontend Build + Backend Build

Execution:

Browser
↓
Frontend
↓
Backend API
↓
Crawler
↓
Scraper
↓
Parser
↓
Processor
↓
Structured Result
↓
Frontend

Quality:

Combined Project
↓
Shared Quality Layer
├── Tool 01 — jscpd
├── Tool 02 — pylint
├── Tool 03 — coverage.py
├── Tool 04 — coverage.py + beniget
├── Tool 05 — pip-audit
├── Tool 06 — semgrep-bandit
├── Tool 07 — radon-lizard
├── Tool 08 — cognitive-ast (complexipy)
├── Tool 09 — cosmic-ray
├── Tool 10 — crosshair
├── Tool 11 — pymcdc
├── Tool 12 — testmon
├── Tool 13 — beniget
└── Tool 14 — pydriller
""".format(
        branch=branch, fe=fe, be=be
    )
    (ROOT / "ARCHITECTURE.txt").write_text(arch, encoding="utf-8", newline="\n")

    # Patch README version fields carefully
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme = readme.replace(prev_branch, branch)
    readme = readme.replace("**Branch name:** `{0}`".format(prev_branch), "**Branch name:** `{0}`".format(branch))
    # fallback if previous branch string already replaced
    import re

    readme = re.sub(r"\*\*Branch name:\*\* `Python_FE[\d.]+_BE[\d.]+`", "**Branch name:** `{0}`".format(branch), readme)
    readme = re.sub(r"\*\*Frontend Python:\*\* `[\d.]+`", "**Frontend Python:** `{0}`".format(fe), readme)
    readme = re.sub(r"\*\*Backend Python:\*\* `[\d.]+`", "**Backend Python:** `{0}`".format(be), readme)
    readme = re.sub(r"py -[\d.]+ -m venv frontend_python/\.venv", "py -{0} -m venv frontend_python/.venv".format(fe), readme)
    readme = re.sub(r"py -[\d.]+ -m venv backend_python/\.venv", "py -{0} -m venv backend_python/.venv".format(be), readme)
    readme = re.sub(r"py -[\d.]+ frontend_python/scripts/build_frontend.py", "py -{0} frontend_python/scripts/build_frontend.py".format(fe), readme)
    readme = re.sub(r"py -[\d.]+ backend_python/scripts/build_backend.py", "py -{0} backend_python/scripts/build_backend.py".format(be), readme)
    readme = re.sub(r"PYTHONPATH=src py -[\d.]+ -m pytest -q", "PYTHONPATH=src py -{0} -m pytest -q".format(fe), readme, count=1)
    readme = re.sub(
        r"cd backend_python && PYTHONPATH=src py -[\d.]+ -m pytest -q",
        "cd backend_python && PYTHONPATH=src py -{0} -m pytest -q".format(be),
        readme,
    )
    readme = re.sub(r"py -[\d.]+ -m frontend\.web_app", "py -{0} -m frontend.web_app".format(fe), readme)
    readme = re.sub(r"py -[\d.]+ -m backend\.api", "py -{0} -m backend.api".format(be), readme)
    (ROOT / "README.md").write_text(readme, encoding="utf-8", newline="\n")

    fe_toml = (ROOT / "frontend_python" / "pyproject.toml").read_text(encoding="utf-8")
    fe_toml = re.sub(r'requires-python = "==[\d.]+\.\*"', 'requires-python = "=={0}.*"'.format(fe), fe_toml)
    (ROOT / "frontend_python" / "pyproject.toml").write_text(fe_toml, encoding="utf-8", newline="\n")

    be_toml = (ROOT / "backend_python" / "pyproject.toml").read_text(encoding="utf-8")
    be_toml = re.sub(r'requires-python = "==[\d.]+\.\*"', 'requires-python = "=={0}.*"'.format(be), be_toml)
    (ROOT / "backend_python" / "pyproject.toml").write_text(be_toml, encoding="utf-8", newline="\n")

    fe_docker = (ROOT / "frontend_python" / "Dockerfile").read_text(encoding="utf-8")
    fe_docker = re.sub(r"ARG PYTHON_VERSION=[\d.]+", "ARG PYTHON_VERSION={0}".format(fe), fe_docker)
    (ROOT / "frontend_python" / "Dockerfile").write_text(fe_docker, encoding="utf-8", newline="\n")

    be_docker = (ROOT / "backend_python" / "Dockerfile").read_text(encoding="utf-8")
    be_docker = re.sub(r"ARG PYTHON_VERSION=[\d.]+", "ARG PYTHON_VERSION={0}".format(be), be_docker)
    (ROOT / "backend_python" / "Dockerfile").write_text(be_docker, encoding="utf-8", newline="\n")

    # Update quality tool language_version fields
    for trigger in (ROOT / "quality").glob("tool-*/trigger.yaml"):
        text = trigger.read_text(encoding="utf-8")
        text = re.sub(r'language_version: "[\d.]+"', 'language_version: "{0}"'.format(fe), text)
        trigger.write_text(text, encoding="utf-8", newline="\n")

    # Default env in source modules
    for path in (
        ROOT / "frontend_python" / "src" / "frontend" / "web_app.py",
        ROOT / "backend_python" / "src" / "backend" / "api.py",
    ):
        text = path.read_text(encoding="utf-8")
        text = re.sub(
            r'BRANCH_NAME = os\.environ\.get\("BRANCH_NAME", "[^"]+"\)',
            'BRANCH_NAME = os.environ.get("BRANCH_NAME", "{0}")'.format(branch),
            text,
        )
        text = re.sub(
            r'FRONTEND_PYTHON = os\.environ\.get\("FRONTEND_PYTHON", "[^"]+"\)',
            'FRONTEND_PYTHON = os.environ.get("FRONTEND_PYTHON", "{0}")'.format(fe),
            text,
        )
        text = re.sub(
            r'BACKEND_PYTHON = os\.environ\.get\("BACKEND_PYTHON", "[^"]+"\)',
            'BACKEND_PYTHON = os.environ.get("BACKEND_PYTHON", "{0}")'.format(be),
            text,
        )
        path.write_text(text, encoding="utf-8", newline="\n")


def main() -> int:
    # Ensure quality tools exist
    run([sys.executable, str(ROOT / "scripts" / "generate_quality_tools.py")])

    status = subprocess.check_output(["git", "status", "--porcelain"], cwd=str(ROOT), text=True)
    # Initial commit on first pair branch if repo has no commits
    has_commit = (
        subprocess.run(["git", "rev-parse", "--verify", "HEAD"], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
        == 0
    )

    previous_fe, previous_be = "3.9", "3.10"
    first = True
    for fe, be in PAIRS:
        branch = "Python_FE{0}_BE{1}".format(fe, be)
        patch_versions(fe, be, previous_fe, previous_be)
        previous_fe, previous_be = fe, be

        if first and not has_commit:
            run(["git", "checkout", "-B", branch])
            run(["git", "add", "-A"])
            run(["git", "commit", "-m", "Initial Web Scraping Crawler Framework ({0})".format(branch)])
            has_commit = True
            first = False
            continue

        run(["git", "checkout", "-B", branch])
        run(["git", "add", "-A"])
        # Commit only if there are staged changes
        diff = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=str(ROOT))
        if diff.returncode != 0:
            run(["git", "commit", "-m", "Configure FE {0} / BE {1} for Web Scraping Crawler Framework".format(fe, be)])
        first = False

    # Stay on the last branch
    print("Created/updated {0} branches:".format(len(PAIRS)))
    for fe, be in PAIRS:
        print(" - Python_FE{0}_BE{1}".format(fe, be))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
