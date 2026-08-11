"""Frontend web app tests."""

from frontend.web_app import create_app


def test_index_renders_versions():
    app = create_app()
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Web Scraping / Crawler Framework" in html
    assert "Frontend Python" in html
    assert "Backend Python" in html
    assert "Crawl / Scrape" in html


def test_meta_endpoint():
    app = create_app()
    client = app.test_client()
    response = client.get("/api/meta")
    assert response.status_code == 200
    data = response.get_json()
    assert data["project"] == "Web Scraping / Crawler Framework"
    assert "frontend_python" in data
    assert "backend_python" in data


def test_tools_status_endpoint():
    app = create_app()
    client = app.test_client()
    response = client.get("/api/tools/status")
    assert response.status_code == 200
    data = response.get_json()
    assert data["expected"] == 14
