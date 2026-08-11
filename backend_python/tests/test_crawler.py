"""Crawler pipeline tests using local fixtures."""

from backend.crawler import crawl_url, summarize_crawl


def test_crawl_fixture_index():
    result = crawl_url("fixture://sample_pages/index.html")
    assert result["status"] == "ok"
    assert result["title"] == "Sample Store Home"
    assert result["page_type"] == "index"
    assert len(result["links"]) >= 2
    assert any(item["sku"] == "SKU-100" for item in result["items"])


def test_crawl_fixture_product():
    result = crawl_url("fixture://sample_pages/product.html")
    assert result["title"] == "Widget Alpha Product"
    assert result["page_type"] == "product"
    assert any(item.get("name") == "Widget Alpha" for item in result["items"])


def test_summarize_crawl():
    summary = summarize_crawl(
        {"title": "T", "status": "ok", "links": [1], "items": [1, 2]}
    )
    assert "status=ok" in summary
    assert "links=1" in summary
