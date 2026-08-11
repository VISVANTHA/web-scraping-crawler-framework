"""HTTP client for talking to the backend API (version-isolated)."""

from __future__ import annotations

import os
from typing import Any, Dict, Optional

import httpx

DEFAULT_BACKEND_URL = os.environ.get("BACKEND_URL", "http://127.0.0.1:8090")


class CrawlerClient:
    """Thin HTTP boundary between frontend and backend."""

    def __init__(self, base_url: Optional[str] = None, timeout: float = 15.0) -> None:
        self.base_url = (base_url or DEFAULT_BACKEND_URL).rstrip("/")
        self.timeout = timeout

    def health(self) -> Dict[str, Any]:
        with httpx.Client(timeout=self.timeout) as client:
            response = client.get("{0}/health".format(self.base_url))
            response.raise_for_status()
            return response.json()

    def info(self) -> Dict[str, Any]:
        with httpx.Client(timeout=self.timeout) as client:
            response = client.get("{0}/info".format(self.base_url))
            response.raise_for_status()
            return response.json()

    def crawl(self, url: str) -> Dict[str, Any]:
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(
                "{0}/crawl".format(self.base_url),
                json={"url": url},
            )
            response.raise_for_status()
            return response.json()


def summarize_crawl(result: Dict[str, Any]) -> str:
    """Create a short human-readable summary (also used for FE/BE duplication)."""
    title = result.get("title") or "Untitled"
    status = result.get("status") or "unknown"
    link_count = len(result.get("links") or [])
    item_count = len(result.get("items") or [])
    return (
        "Crawl summary for '{0}': status={1}, links={2}, items={3}".format(
            title, status, link_count, item_count
        )
    )
