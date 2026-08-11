"""HTML parser: extract title, links, and product-like items."""

from __future__ import annotations

from typing import Any, Dict, List

from bs4 import BeautifulSoup


def parse_html(html: str, source: str) -> Dict[str, Any]:
    """Parse HTML into a structured intermediate document."""
    soup = BeautifulSoup(html, "html.parser")

    title_tag = soup.find("title")
    title = title_tag.get_text(strip=True) if title_tag else ""

    links: List[Dict[str, str]] = []
    for anchor in soup.find_all("a", href=True):
        links.append(
            {
                "href": anchor["href"],
                "text": anchor.get_text(strip=True),
            }
        )

    items: List[Dict[str, str]] = []
    for li in soup.select("li[data-sku]"):
        items.append(
            {
                "sku": li.get("data-sku", ""),
                "name": li.get_text(strip=True),
            }
        )

    product = soup.select_one("article.product")
    if product is not None:
        name_el = product.select_one(".product-name")
        price_el = product.select_one(".product-price")
        sku = product.get("data-sku", "")
        items.append(
            {
                "sku": sku,
                "name": name_el.get_text(strip=True) if name_el else "",
                "price": price_el.get_text(strip=True) if price_el else "",
            }
        )

    page_type = "product" if product is not None else "index"
    if "product" in source.lower():
        page_type = "product"

    return {
        "source": source,
        "title": title,
        "links": links,
        "items": items,
        "page_type": page_type,
        "raw_length": len(html),
    }
