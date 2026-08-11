#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
python scripts/build_frontend.py
PYTHONPATH=src python -m pytest -q
echo "Frontend build + tests PASS"
