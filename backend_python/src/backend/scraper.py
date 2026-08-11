"""HTML scraper: fetch remote pages or local fixture files."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

import httpx

# Repo root: backend_python/src/backend -> ../../../..
_REPO_ROOT = Path(__file__).resolve().parents[3]
_FIXTURES_ROOT = Path(os.environ.get("FIXTURES_ROOT", str(_REPO_ROOT / "fixtures")))


def resolve_fixture_path(url: str) -> Optional[Path]:
    """Map fixture:// URLs to files under fixtures/."""
    if not url.startswith("fixture://"):
        return None
    rel = url[len("fixture://") :].lstrip("/")
    path = (_FIXTURES_ROOT / rel).resolve()
    if not str(path).startswith(str(_FIXTURES_ROOT.resolve())):
        raise ValueError("Fixture path escapes fixtures root")
    return path


def fetch_html(url: str, timeout: float = 10.0) -> str:
    """Fetch HTML from an HTTP(S) URL or a fixture:// path."""
    fixture = resolve_fixture_path(url)
    if fixture is not None:
        if not fixture.is_file():
            raise FileNotFoundError("Fixture not found: {0}".format(fixture))
        return fixture.read_text(encoding="utf-8")

    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Unsupported URL scheme: {0}".format(parsed.scheme or "none"))

    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        response = client.get(url)
        response.raise_for_status()
        return response.text
