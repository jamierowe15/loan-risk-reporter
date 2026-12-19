# syntax=docker/dockerfile:1
# ---- build: wheels for the app and every dependency
FROM python:3.15-slim AS build
WORKDIR /src
COPY pyproject.toml README.md LICENSE ./
COPY src ./src
RUN pip wheel --no-cache-dir --wheel-dir /wheels .

# ---- runtime: small, non-root, read-only friendly
FROM python:3.15-slim
LABEL org.opencontainers.image.title="loan-risk-reporter" \
      org.opencontainers.image.description="Expected-loss analytics API" \
      org.opencontainers.image.source="https://github.com/jamierowe15/loan-risk-reporter" \
      org.opencontainers.image.licenses="MIT"
RUN useradd --create-home --uid 10001 app
WORKDIR /app
COPY --from=build /wheels /wheels
RUN pip install --no-cache-dir /wheels/* && rm -rf /wheels
COPY data ./data
USER 10001
ENV DATA_FILE=/app/data/loans.csv \
    DATABASE_URL=sqlite:////tmp/loans.db \
    LLM_DISABLED=1 \
    PYTHONUNBUFFERED=1
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(urllib.request.urlopen('http://127.0.0.1:8000/health').status != 200)"
CMD ["uvicorn", "loan_risk.api:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
