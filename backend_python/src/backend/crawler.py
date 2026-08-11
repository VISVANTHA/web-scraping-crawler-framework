"""Crawler orchestration: scrape → parse → process."""

from __future__ import annotations

from typing import Any, Dict

from backend.parser import parse_html
from backend.processor import process_document
from backend.scraper import fetch_html


def crawl_url(url: str) -> Dict[str, Any]:
    """Run the full crawler pipeline for a single URL."""
    html = fetch_html(url)
    parsed = parse_html(html, source=url)
    return process_document(parsed)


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
