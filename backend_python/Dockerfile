ARG PYTHON_VERSION=3.12
FROM python:${PYTHON_VERSION}-slim AS builder

WORKDIR /app
COPY backend_python/pyproject.toml ./
COPY backend_python/src ./src
COPY backend_python/tests ./tests
COPY backend_python/scripts ./scripts
COPY fixtures /fixtures

ENV FIXTURES_ROOT=/fixtures \
    PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
RUN pip install --no-cache-dir -e ".[dev]" \
 && python scripts/build_backend.py \
 && PYTHONPATH=src pytest -q

FROM python:${PYTHON_VERSION}-slim AS runtime
WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    BACKEND_HOST=0.0.0.0 \
    BACKEND_PORT=8090 \
    FIXTURES_ROOT=/fixtures

COPY --from=builder /app /app
COPY --from=builder /fixtures /fixtures
RUN pip install --no-cache-dir -e .

EXPOSE 8090
CMD ["python", "-m", "backend.api"]
