"""Processor: normalize parsed documents into structured JSON results."""

from __future__ import annotations

from typing import Any, Dict, List


def _normalize_link(link: Dict[str, str]) -> Dict[str, str]:
    return {
        "href": (link.get("href") or "").strip(),
        "text": (link.get("text") or "").strip(),
    }


def _normalize_item(item: Dict[str, str]) -> Dict[str, str]:
    result = {
        "sku": (item.get("sku") or "").strip(),
        "name": (item.get("name") or "").strip(),
    }
    price = (item.get("price") or "").strip()
    if price:
        result["price"] = price
    return result


def process_document(parsed: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize parser output into the public crawl result schema."""
    links: List[Dict[str, str]] = [
        _normalize_link(link) for link in parsed.get("links") or []
    ]
    items: List[Dict[str, str]] = [
        _normalize_item(item) for item in parsed.get("items") or []
    ]

    # Intentional branching for complexity tools (radon/complexipy).
    page_type = parsed.get("page_type") or "unknown"
    title = (parsed.get("title") or "").strip()
    status = "ok"
    warnings: List[str] = []

    if not title:
        status = "partial"
        warnings.append("missing_title")
        page_type = "unknown"
    elif page_type == "product":
        if not items:
            status = "partial"
            warnings.append("product_without_items")
        elif len(items) > 1:
            warnings.append("multiple_product_items")
    elif page_type == "index":
        if not links:
            warnings.append("index_without_links")
        if not items:
            warnings.append("index_without_items")
    else:
        if not links and not items:
            status = "empty"
            warnings.append("no_extractable_content")

    result: Dict[str, Any] = {
        "source": parsed.get("source", ""),
        "title": title,
        "links": links,
        "items": items,
        "page_type": page_type,
        "status": status,
    }
    if warnings:
        result["warnings"] = warnings
    return result
