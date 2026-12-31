# SPDX-License-Identifier: MIT
"""Structured JSON logging and Prometheus metrics (the signals Splunk/Dynatrace/Datadog ingest)."""

from __future__ import annotations

import json
import logging
import sys
from datetime import UTC, datetime

from prometheus_client import Counter, Gauge, Histogram

REQUESTS = Counter("lrr_http_requests_total", "HTTP requests", ["method", "route", "status"])
LATENCY = Histogram(
    "lrr_http_request_seconds",
    "HTTP request latency",
    ["route"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5),
)
PORTFOLIO_EL = Gauge("lrr_portfolio_expected_loss_dollars", "Total expected loss")
PORTFOLIO_LOANS = Gauge("lrr_portfolio_loans", "Loans loaded")
REJECTED = Gauge("lrr_batch_rejected_records", "Records rejected by the last batch")


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        payload.update(getattr(record, "extra_fields", {}))
        if record.exc_info:
            payload["exc"] = self.formatException(record.exc_info)
        return json.dumps(payload)


def configure_logging(level: str = "INFO") -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(level)
    logging.getLogger("uvicorn.access").disabled = True  # replaced by our structured access log


def log_event(
    logger: logging.Logger, msg: str, level: int = logging.INFO, **fields: object
) -> None:
    logger.log(level, msg, extra={"extra_fields": fields})
