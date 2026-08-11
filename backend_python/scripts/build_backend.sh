#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
python scripts/build_backend.py
PYTHONPATH=src python -m pytest -q
echo "Backend build + tests PASS"
