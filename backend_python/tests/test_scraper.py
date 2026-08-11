"""Scraper unit tests."""

import pytest

from backend.scraper import fetch_html, resolve_fixture_path


def test_resolve_fixture_path():
    path = resolve_fixture_path("fixture://sample_pages/index.html")
    assert path is not None
    assert path.name == "index.html"
    assert path.is_file()


def test_fetch_fixture_html():
    html = fetch_html("fixture://sample_pages/index.html")
    assert "Sample Store" in html


def test_unsupported_scheme():
    with pytest.raises(ValueError):
        fetch_html("ftp://example.com/file")
