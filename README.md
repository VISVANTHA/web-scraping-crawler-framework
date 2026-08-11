# Web Scraping / Crawler Framework

Minimal, realistic split-version crawler project with a browser UI frontend, FastAPI backend, fixture-driven crawl pipeline, and a shared 14-tool quality layer.

## Branch

- **Branch name:** `Python_FE3.10_BE3.11`
- **Frontend Python:** `3.10`
- **Backend Python:** `3.11`
- **Rule:** Frontend and Backend versions are never equal.

## Architecture

See [`ARCHITECTURE.txt`](ARCHITECTURE.txt).

```
Browser → Frontend Web UI → Backend API → Crawler → Scraper → Parser → Processor → Structured JSON → Frontend
```

## Installation

### Docker (recommended — preserves exact FE/BE versions)

```bash
docker compose build
docker compose up -d
```

### Native (requires matching Python interpreters)

```bash
# Frontend (exact FE version)
py -3.10 -m venv frontend_python/.venv
frontend_python/.venv/Scripts/pip install -e "frontend_python[dev]"

# Backend (exact BE version)
py -3.11 -m venv backend_python/.venv
backend_python/.venv/Scripts/pip install -e "backend_python[dev]"
```

## Frontend build

```bash
py -3.10 frontend_python/scripts/build_frontend.py
# or
bash frontend_python/scripts/build_frontend.sh
```

Output: `frontend_python/build/dist/`

## Backend build

```bash
py -3.11 backend_python/scripts/build_backend.py
# or
bash backend_python/scripts/build_backend.sh
```

Output: `backend_python/build/dist/`

## Full build / integration

```bash
python run_combined_crawler.py --mode docker
# fallback when local interpreters exist:
python run_combined_crawler.py --mode native
```

## Frontend run

```bash
# Docker
docker compose up frontend

# Native
set BACKEND_URL=http://127.0.0.1:8090
py -3.10 -m frontend.web_app
```

## Backend run

```bash
# Docker
docker compose up backend

# Native
set FIXTURES_ROOT=%CD%\fixtures
py -3.11 -m backend.api
```

## Accessible URLs (when services are running locally)

- **Frontend URL:** `http://127.0.0.1:8080`
- **Backend Health URL:** `http://127.0.0.1:8090/health`
- **Backend Crawl API:** `POST http://127.0.0.1:8090/crawl`

These are real loopback URLs only when the services are actually bound on this host.

## Crawler execution

```bash
curl -X POST http://127.0.0.1:8090/crawl ^
  -H "Content-Type: application/json" ^
  -d "{\"url\":\"fixture://sample_pages/index.html\"}"
```

Or use the browser UI URL input (defaults to the fixture page).

## Test execution

```bash
cd frontend_python && PYTHONPATH=src py -3.10 -m pytest -q
cd backend_python && PYTHONPATH=src py -3.11 -m pytest -q
```

## 14 tool execution

All tools live **only** under `quality/tool-01` … `quality/tool-14`.

```bash
python run_combined_crawler.py --tools-only
# or per tool:
python quality/tool-01/run_jscpd.py
python quality/tool-02/run_pylint.py
# ...
python quality/tool-14/run_pydriller.py
```

## Expected results

- Frontend build: PASS
- Backend build: PASS
- Integration FE→BE: PASS
- Fixture crawl returns title `Sample Store Home`
- 14/14 tools present under `quality/`
- Duplicate tool directories outside `quality/`: 0

## Runtime notes

- Host may only have a newer system Python; Docker Compose is the primary way to enforce FE/BE versions.
- Native fallback uses `py -3.x` / pyenv-win interpreters when installed.
- Do not create `frontend_python/quality/` or `backend_python/quality/`.
