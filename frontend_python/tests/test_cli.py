"""Frontend CLI tests."""

from frontend.cli import main


def test_cli_health_failure_without_backend(monkeypatch):
    class BoomClient:
        def __init__(self, base_url=None):
            pass

        def health(self):
            raise RuntimeError("backend offline")

        def crawl(self, url):
            raise RuntimeError("backend offline")

    monkeypatch.setattr("frontend.cli.CrawlerClient", BoomClient)
    assert main(["--health-only"]) == 1


def test_cli_crawl_success(monkeypatch, capsys):
    class OkClient:
        def __init__(self, base_url=None):
            pass

        def crawl(self, url):
            return {"result": {"title": "Sample Store Home", "status": "ok"}}

    monkeypatch.setattr("frontend.cli.CrawlerClient", OkClient)
    assert main(["--url", "fixture://sample_pages/index.html"]) == 0
    out = capsys.readouterr().out
    assert "Sample Store Home" in out
