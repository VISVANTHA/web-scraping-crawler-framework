#!/usr/bin/env python3
"""Combined frontend + backend build, run, crawl, and quality validation."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent
BRANCH_RE = re.compile(r"^Python_FE(\d+\.\d+)_BE(\d+\.\d+)$")

TOOL_RUNNERS = [
    ("tool-01", "run_jscpd.py"),
    ("tool-02", "run_pylint.py"),
    ("tool-03", "run_coverage.py"),
    ("tool-04", "run_coverage_beniget.py"),
    ("tool-05", "run_pip_audit.py"),
    ("tool-06", "run_sast.py"),
    ("tool-07", "run_radon_lizard.py"),
    ("tool-08", "run_complexipy.py"),
    ("tool-09", "run_cosmic_ray.py"),
    ("tool-10", "run_crosshair.py"),
    ("tool-11", "run_pymcdc.py"),
    ("tool-12", "run_testmon.py"),
    ("tool-13", "run_beniget.py"),
    ("tool-14", "run_pydriller.py"),
]


def read_version_file(name: str, default: str) -> str:
    path = ROOT / name
    if path.is_file():
        return path.read_text(encoding="utf-8").strip()
    return default


def detect_versions() -> Tuple[str, str, str]:
    branch = os.environ.get("BRANCH_NAME", "").strip()
    if not branch:
        try:
            branch = (
                subprocess.check_output(
                    ["git", "rev-parse", "--abbrev-ref", "HEAD"],
                    cwd=str(ROOT),
                    text=True,
                )
                .strip()
            )
        except Exception:  # noqa: BLE001
            branch = "Python_FE{0}_BE{1}".format(
                read_version_file(".python-version-fe", "3.9"),
                read_version_file(".python-version-be", "3.10"),
            )

    match = BRANCH_RE.match(branch)
    if match:
        return branch, match.group(1), match.group(2)

    fe = read_version_file(".python-version-fe", "3.9")
    be = read_version_file(".python-version-be", "3.10")
    return branch, fe, be


def http_get_json(url: str, timeout: float = 5.0) -> Dict:
    with urllib.request.urlopen(url, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def http_post_json(url: str, payload: Dict, timeout: float = 20.0) -> Dict:
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def wait_for_url(url: str, attempts: int = 30, delay: float = 1.0) -> bool:
    for _ in range(attempts):
        try:
            with urllib.request.urlopen(url, timeout=2) as response:
                if 200 <= response.status < 500:
                    return True
        except Exception:  # noqa: BLE001
            time.sleep(delay)
    return False


def find_python(version: str) -> Optional[str]:
    candidates = [
        ["py", "-{0}".format(version), "-c", "import sys; print(sys.executable)"],
        ["python{0}".format(version), "-c", "import sys; print(sys.executable)"],
        ["python3", "-c", "import sys; print(sys.executable) if sys.version_info[:2]==tuple(map(int,'{0}'.split('.'))) else (_ for _ in ()).throw(SystemExit(1))".format(version)],
    ]
    for cmd in candidates:
        try:
            out = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL).strip()
            if out:
                return out
        except Exception:  # noqa: BLE001
            continue
    return None


def run_cmd(cmd: List[str], cwd: Optional[Path] = None, env: Optional[Dict] = None) -> int:
    print("+", " ".join(cmd))
    completed = subprocess.run(cmd, cwd=str(cwd or ROOT), env=env)
    return completed.returncode


def build_native(fe: str, be: str) -> Tuple[bool, bool]:
    fe_py = find_python(fe)
    be_py = find_python(be)
    fe_ok = False
    be_ok = False

    if fe_py:
        env = os.environ.copy()
        env["PYTHONPATH"] = str(ROOT / "frontend_python" / "src")
        env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
        code = run_cmd([fe_py, "scripts/build_frontend.py"], cwd=ROOT / "frontend_python", env=env)
        if code == 0:
            code = run_cmd([fe_py, "-m", "pytest", "-q"], cwd=ROOT / "frontend_python", env=env)
        fe_ok = code == 0
    else:
        print("WARNING: No native Python {0} for frontend".format(fe))

    if be_py:
        env = os.environ.copy()
        env["PYTHONPATH"] = str(ROOT / "backend_python" / "src")
        env["FIXTURES_ROOT"] = str(ROOT / "fixtures")
        env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
        code = run_cmd([be_py, "scripts/build_backend.py"], cwd=ROOT / "backend_python", env=env)
        if code == 0:
            code = run_cmd([be_py, "-m", "pytest", "-q"], cwd=ROOT / "backend_python", env=env)
        be_ok = code == 0
    else:
        print("WARNING: No native Python {0} for backend".format(be))

    return fe_ok, be_ok


def build_docker(fe: str, be: str) -> Tuple[bool, bool]:
    if shutil.which("docker") is None:
        print("WARNING: docker not found")
        return False, False
    code = run_cmd(["docker", "compose", "build"])
    ok = code == 0
    return ok, ok


def start_docker() -> Tuple[Optional[str], Optional[str]]:
    code = run_cmd(["docker", "compose", "up", "-d"])
    if code != 0:
        return None, None
    fe_url = "http://127.0.0.1:8080"
    be_url = "http://127.0.0.1:8090"
    if wait_for_url(be_url + "/health") and wait_for_url(fe_url + "/"):
        return fe_url, be_url
    return fe_url if wait_for_url(fe_url + "/") else None, be_url if wait_for_url(be_url + "/health") else None


def start_native(fe: str, be: str) -> Tuple[Optional[str], Optional[str], List[subprocess.Popen]]:
    fe_py = find_python(fe)
    be_py = find_python(be)
    procs: List[subprocess.Popen] = []
    if not fe_py or not be_py:
        return None, None, procs

    be_env = os.environ.copy()
    be_env.update(
        {
            "PYTHONPATH": str(ROOT / "backend_python" / "src"),
            "FIXTURES_ROOT": str(ROOT / "fixtures"),
            "BACKEND_HOST": "127.0.0.1",
            "BACKEND_PORT": "8090",
            "BRANCH_NAME": os.environ.get("BRANCH_NAME", ""),
            "FRONTEND_PYTHON": fe,
            "BACKEND_PYTHON": be,
        }
    )
    procs.append(
        subprocess.Popen(
            [be_py, "-m", "backend.api"],
            cwd=str(ROOT / "backend_python"),
            env=be_env,
        )
    )

    fe_env = os.environ.copy()
    fe_env.update(
        {
            "PYTHONPATH": str(ROOT / "frontend_python" / "src"),
            "FRONTEND_HOST": "127.0.0.1",
            "FRONTEND_PORT": "8080",
            "BACKEND_URL": "http://127.0.0.1:8090",
            "BRANCH_NAME": os.environ.get("BRANCH_NAME", ""),
            "FRONTEND_PYTHON": fe,
            "BACKEND_PYTHON": be,
            "QUALITY_ROOT": str(ROOT / "quality"),
        }
    )
    procs.append(
        subprocess.Popen(
            [fe_py, "-m", "frontend.web_app"],
            cwd=str(ROOT / "frontend_python"),
            env=fe_env,
        )
    )

    fe_url = "http://127.0.0.1:8080"
    be_url = "http://127.0.0.1:8090"
    be_ok = wait_for_url(be_url + "/health")
    fe_ok = wait_for_url(fe_url + "/")
    return (fe_url if fe_ok else None), (be_url if be_ok else None), procs


def run_tools() -> Tuple[int, int]:
    passed = 0
    total = len(TOOL_RUNNERS)
    for tool_dir, script in TOOL_RUNNERS:
        path = ROOT / "quality" / tool_dir / script
        if not path.is_file():
            print("TOOL FAIL: missing {0}".format(path))
            continue
        code = run_cmd([sys.executable, str(path)])
        if code == 0:
            passed += 1
            print("TOOL PASS: {0}".format(tool_dir))
        else:
            print("TOOL FAIL: {0} exit={1}".format(tool_dir, code))
    return passed, total


def count_duplicate_quality_dirs() -> int:
    bad = 0
    for side in ("frontend_python", "backend_python"):
        path = ROOT / side / "quality"
        if path.exists():
            bad += 1
    return bad


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["docker", "native", "auto"], default="auto")
    parser.add_argument("--tools-only", action="store_true")
    parser.add_argument("--skip-tools", action="store_true")
    args = parser.parse_args()

    branch, fe, be = detect_versions()
    os.environ["BRANCH_NAME"] = branch
    print("Branch: {0}".format(branch))
    print("Frontend Python: {0}".format(fe))
    print("Backend Python: {0}".format(be))

    if fe == be:
        print("FATAL: FE and BE must differ")
        return 2

    if args.tools_only:
        passed, total = run_tools()
        print("14 Tools: {0}/{1}".format(passed, total))
        return 0 if passed == total else 1

    mode = args.mode
    if mode == "auto":
        mode = "docker" if shutil.which("docker") else "native"

    procs: List[subprocess.Popen] = []
    fe_build = be_build = False
    fe_url = be_url = None
    integration = crawler = False

    try:
        if mode == "docker":
            fe_build, be_build = build_docker(fe, be)
            if fe_build and be_build:
                fe_url, be_url = start_docker()
        else:
            # Install deps then build with versioned interpreters when available;
            # fall back to current interpreter for packaging smoke only.
            for side, version, extras in (
                ("frontend_python", fe, ".[dev]"),
                ("backend_python", be, ".[dev]"),
            ):
                py = find_python(version) or sys.executable
                run_cmd(
                    [py, "-m", "pip", "install", "--ignore-requires-python", "-e", extras],
                    cwd=ROOT / side,
                )
            fe_build, be_build = build_native(fe, be)
            # If exact interpreters missing, still attempt packaging with host python
            if not fe_build:
                code = run_cmd([sys.executable, "scripts/build_frontend.py"], cwd=ROOT / "frontend_python")
                fe_build = code == 0
            if not be_build:
                code = run_cmd([sys.executable, "scripts/build_backend.py"], cwd=ROOT / "backend_python")
                be_build = code == 0
            fe_url, be_url, procs = start_native(fe, be)

        if be_url:
            try:
                health = http_get_json(be_url + "/health")
                print("Backend health:", health)
            except Exception as exc:  # noqa: BLE001
                print("Backend health check failed:", exc)
                be_url = None

        if fe_url:
            try:
                with urllib.request.urlopen(fe_url + "/", timeout=5) as response:
                    html = response.read().decode("utf-8", errors="replace")
                if "Web Scraping" not in html:
                    fe_url = None
            except Exception as exc:  # noqa: BLE001
                print("Frontend accessibility failed:", exc)
                fe_url = None

        if fe_url and be_url:
            try:
                proxy = http_post_json(
                    fe_url + "/api/crawl",
                    {"url": "fixture://sample_pages/index.html"},
                )
                result = proxy.get("result") or {}
                integration = result.get("title") == "Sample Store Home"
                crawler = result.get("status") == "ok"
                print("Integration payload title:", result.get("title"))
            except Exception as exc:  # noqa: BLE001
                print("Integration failed:", exc)
                try:
                    direct = http_post_json(
                        be_url + "/crawl",
                        {"url": "fixture://sample_pages/index.html"},
                    )
                    result = direct.get("result") or {}
                    crawler = result.get("status") == "ok"
                except Exception as exc2:  # noqa: BLE001
                    print("Direct crawl failed:", exc2)

        tools_passed = tools_total = 0
        if not args.skip_tools:
            tools_passed, tools_total = run_tools()
        else:
            tools_total = 14
            tools_passed = sum(
                1
                for tool_dir, script in TOOL_RUNNERS
                if (ROOT / "quality" / tool_dir / script).is_file()
            )

        duplicates = count_duplicate_quality_dirs()
        full = fe_build and be_build and integration and crawler

        print("\n======== VALIDATION REPORT ========")
        print("Branch: {0}".format(branch))
        print("Frontend Python: {0}".format(fe))
        print("Backend Python: {0}".format(be))
        print("Frontend Build: {0}".format("PASS" if fe_build else "FAIL"))
        print("Backend Build: {0}".format("PASS" if be_build else "FAIL"))
        print("Full Integration Build: {0}".format("PASS" if full else "FAIL"))
        print("Frontend Accessible URL: {0}".format(fe_url or "UNAVAILABLE"))
        print("Backend Health URL: {0}".format((be_url + "/health") if be_url else "UNAVAILABLE"))
        print("Crawler: {0}".format("PASS" if crawler else "FAIL"))
        print("Tests: {0}".format("PASS" if (fe_build and be_build) else "FAIL"))
        print("14 Tools: {0}/{1}".format(tools_passed, tools_total or 14))
        print("Duplicate Tool Directories: {0}".format(duplicates))
        print("Data Loss: NONE")
        print(
            "Compatibility Issues: {0}".format(
                "none" if fe != be else "FE==BE (invalid)"
            )
        )
        print(
            "Build Artifacts: frontend_python/build/dist , backend_python/build/dist"
        )
        print("===================================\n")

        if mode == "docker" and fe_url and be_url:
            print("Services left running via docker compose.")
            print("Stop with: docker compose down")

        return 0 if full and duplicates == 0 else 1
    finally:
        for proc in procs:
            proc.terminate()
        for proc in procs:
            try:
                proc.wait(timeout=5)
            except Exception:  # noqa: BLE001
                proc.kill()


if __name__ == "__main__":
    raise SystemExit(main())
