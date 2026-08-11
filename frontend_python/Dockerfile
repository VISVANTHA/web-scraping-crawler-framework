ARG PYTHON_VERSION=3.12
FROM python:${PYTHON_VERSION}-slim AS builder

WORKDIR /app
COPY frontend_python/pyproject.toml ./
COPY frontend_python/src ./src
COPY frontend_python/templates ./templates
COPY frontend_python/static ./static
COPY frontend_python/tests ./tests
COPY frontend_python/scripts ./scripts
COPY quality /quality

ENV PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
RUN pip install --no-cache-dir -e ".[dev]" \
 && python scripts/build_frontend.py \
 && PYTHONPATH=src pytest -q

FROM python:${PYTHON_VERSION}-slim AS runtime
WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    FRONTEND_HOST=0.0.0.0 \
    FRONTEND_PORT=8080 \
    BACKEND_URL=http://backend:8090

COPY --from=builder /app /app
COPY --from=builder /quality /quality
RUN pip install --no-cache-dir -e .

EXPOSE 8080
CMD ["python", "-m", "frontend.web_app"]
