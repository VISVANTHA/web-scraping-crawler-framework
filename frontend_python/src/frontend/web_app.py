"""Flask web UI for the Web Scraping / Crawler Framework."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict

from flask import Flask, jsonify, render_template, request

from frontend import __version__
from frontend.crawler_client import CrawlerClient

BRANCH_NAME = os.environ.get("BRANCH_NAME", "Python_FE3.11_BE3.12")
FRONTEND_PYTHON = os.environ.get("FRONTEND_PYTHON", "3.11")
BACKEND_PYTHON = os.environ.get("BACKEND_PYTHON", "3.12")
BACKEND_URL = os.environ.get("BACKEND_URL", "http://127.0.0.1:8090")

_PACKAGE_ROOT = Path(__file__).resolve().parents[2]
_TEMPLATE_DIR = _PACKAGE_ROOT / "templates"
_STATIC_DIR = _PACKAGE_ROOT / "static"


def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder=str(_TEMPLATE_DIR),
        static_folder=str(_STATIC_DIR),
    )

    @app.route("/")
    def index():
        return render_template(
            "index.html",
            project_title="Web Scraping / Crawler Framework",
            branch_name=BRANCH_NAME,
            frontend_python=FRONTEND_PYTHON,
            backend_python=BACKEND_PYTHON,
            backend_url=BACKEND_URL,
            frontend_version=__version__,
        )

    @app.route("/api/meta")
    def meta():
        return jsonify(
            {
                "project": "Web Scraping / Crawler Framework",
                "branch": BRANCH_NAME,
                "frontend_python": FRONTEND_PYTHON,
                "backend_python": BACKEND_PYTHON,
                "backend_url": BACKEND_URL,
                "frontend_version": __version__,
            }
        )

    @app.route("/api/health")
    def frontend_health():
        client = CrawlerClient(base_url=BACKEND_URL)
        backend_health: Dict[str, Any]
        backend_ok = False
        error = None
        try:
            backend_health = client.health()
            backend_ok = backend_health.get("status") == "ok"
        except Exception as exc:  # noqa: BLE001
            backend_health = {}
            error = str(exc)

        return jsonify(
            {
                "status": "ok" if backend_ok else "degraded",
                "frontend": "ok",
                "backend": backend_health,
                "backend_reachable": backend_ok,
                "error": error,
                "branch": BRANCH_NAME,
                "frontend_python": FRONTEND_PYTHON,
                "backend_python": BACKEND_PYTHON,
            }
        )

    @app.route("/api/crawl", methods=["POST"])
    def api_crawl():
        payload = request.get_json(silent=True) or {}
        url = (payload.get("url") or "").strip()
        if not url:
            return jsonify({"error": "url is required"}), 400

        client = CrawlerClient(base_url=BACKEND_URL)
        try:
            data = client.crawl(url)
            return jsonify(data)
        except Exception as exc:  # noqa: BLE001
            return jsonify({"error": str(exc), "status": "error"}), 502

    @app.route("/api/tools/status")
    def tools_status():
        candidates = [
            Path(__file__).resolve().parents[3] / "quality",
            Path("/quality"),
            Path(os.environ.get("QUALITY_ROOT", "")) if os.environ.get("QUALITY_ROOT") else None,
        ]
        quality_root = next((p for p in candidates if p and p.is_dir()), None)
        tools = []
        if quality_root is not None:
            for entry in sorted(quality_root.iterdir()):
                if entry.is_dir() and entry.name.startswith("tool-"):
                    tools.append(
                        {
                            "id": entry.name,
                            "present": True,
                            "has_trigger": (entry / "trigger.yaml").is_file(),
                        }
                    )
        return jsonify(
            {
                "count": len(tools),
                "expected": 14,
                "tools": tools,
                "status": "ok" if len(tools) == 14 else "incomplete",
            }
        )

    return app


app = create_app()


def main() -> None:
    host = os.environ.get("FRONTEND_HOST", "0.0.0.0")
    port = int(os.environ.get("FRONTEND_PORT", "8080"))
    app.run(host=host, port=port, debug=False)


if __name__ == "__main__":
    main()
