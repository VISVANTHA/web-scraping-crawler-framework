"""Minimal FastAPI backend for the crawler framework."""

from __future__ import annotations

import os
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend import __version__
from backend.crawler import crawl_url, summarize_crawl

BRANCH_NAME = os.environ.get("BRANCH_NAME", "Python_FE3.11_BE3.12")
BACKEND_PYTHON = os.environ.get("BACKEND_PYTHON", "3.12")
FRONTEND_PYTHON = os.environ.get("FRONTEND_PYTHON", "3.11")

app = FastAPI(
    title="Web Scraping Crawler Backend",
    version=__version__,
    description="Backend API for Web Scraping / Crawler Framework",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CrawlRequest(BaseModel):
    url: str = Field(..., description="HTTP(S) URL or fixture:// path")


class CrawlResponse(BaseModel):
    result: Dict[str, Any]
    summary: str
    branch: str
    backend_python: str


@app.get("/health")
def health() -> Dict[str, Any]:
    """Health endpoint for build/runtime validation."""
    return {
        "status": "ok",
        "service": "backend",
        "version": __version__,
        "branch": BRANCH_NAME,
        "frontend_python": FRONTEND_PYTHON,
        "backend_python": BACKEND_PYTHON,
    }


@app.get("/info")
def info() -> Dict[str, Any]:
    """Expose version metadata for the frontend UI."""
    return {
        "project": "Web Scraping / Crawler Framework",
        "branch": BRANCH_NAME,
        "frontend_python": FRONTEND_PYTHON,
        "backend_python": BACKEND_PYTHON,
        "endpoints": ["/health", "/info", "/crawl"],
    }


@app.post("/crawl", response_model=CrawlResponse)
def crawl(payload: CrawlRequest) -> CrawlResponse:
    """Execute crawler → scraper → parser → processor pipeline."""
    url = (payload.url or "").strip()
    if not url:
        raise HTTPException(status_code=400, detail="url is required")
    try:
        result = crawl_url(url)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001 - surface crawl errors to client
        raise HTTPException(status_code=502, detail="Crawl failed: {0}".format(exc)) from exc

    return CrawlResponse(
        result=result,
        summary=summarize_crawl(result),
        branch=BRANCH_NAME,
        backend_python=BACKEND_PYTHON,
    )


def create_app() -> FastAPI:
    return app


def main(host: Optional[str] = None, port: Optional[int] = None) -> None:
    import uvicorn

    uvicorn.run(
        "backend.api:app",
        host=host or os.environ.get("BACKEND_HOST", "0.0.0.0"),
        port=int(port or os.environ.get("BACKEND_PORT", "8090")),
        reload=False,
    )


if __name__ == "__main__":
    main()
