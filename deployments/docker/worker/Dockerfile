# Worker image — background processing (document pipelines, batch evals,
# embedding/ingestion jobs). Same base as the API service; different entrypoint.

FROM python:3.11-slim AS build
WORKDIR /app
COPY pyproject.toml ./
RUN pip install --no-cache-dir --prefix=/install ".[loaders,retrieval,evals]"

FROM python:3.11-slim AS runtime
WORKDIR /app
RUN useradd --create-home --uid 10001 appuser

COPY --from=build /install /usr/local
COPY lib ./lib
COPY patterns ./patterns
COPY evals ./evals

USER appuser

# Override at run time with the actual job, e.g.:
#   docker run worker python -m evals.framework.run --suite default
CMD ["python", "patterns/document-processing/main.py"]
