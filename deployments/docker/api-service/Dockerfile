# API service image — runs the FastAPI RAG service.
# Multi-stage: build deps in one layer, ship a slim runtime.

# --- build stage ------------------------------------------------------------
FROM python:3.11-slim AS build
WORKDIR /app

# Install deps first, in their own layer, so code changes don't re-trigger it.
COPY pyproject.toml ./
RUN pip install --no-cache-dir --prefix=/install ".[demos]"

# --- runtime stage ----------------------------------------------------------
FROM python:3.11-slim AS runtime
WORKDIR /app

# Run as a non-root user — a baseline container-security control.
RUN useradd --create-home --uid 10001 appuser

COPY --from=build /install /usr/local
COPY lib ./lib
COPY demos/fastapi-service ./demos/fastapi-service

USER appuser
EXPOSE 8000

# Honor the platform health check so orchestrators see real liveness.
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

CMD ["uvicorn", "demos.fastapi-service.main:app", "--host", "0.0.0.0", "--port", "8000"]
