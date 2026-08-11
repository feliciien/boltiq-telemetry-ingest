"""Prometheus metrics for telemetry ingest."""

from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from typing import Optional


# Counters
trades_parsed_total = Counter(
    "boltiq_trades_parsed_total",
    "Total number of trades parsed",
    ["format", "status"]  # format: csv/xlsx, status: success/error
)

trades_validated_total = Counter(
    "boltiq_trades_validated_total",
    "Total number of trades validated",
    ["status"]  # valid/invalid
)

trades_written_total = Counter(
    "boltiq_trades_written_total",
    "Total number of trades written to InfluxDB",
    ["status"]  # success/error
)

trades_quarantined_total = Counter(
    "boltiq_trades_quarantined_total",
    "Total number of trades quarantined",
)

# Histograms
parse_duration_seconds = Histogram(
    "boltiq_parse_duration_seconds",
    "Time spent parsing trade files",
    ["format"]
)

validate_duration_seconds = Histogram(
    "boltiq_validate_duration_seconds",
    "Time spent validating trades",
)

write_duration_seconds = Histogram(
    "boltiq_write_duration_seconds",
    "Time spent writing to InfluxDB",
)

# Gauges
active_connections = Gauge(
    "boltiq_active_connections",
    "Number of active connections (for server mode)"
)

last_parse_timestamp = Gauge(
    "boltiq_last_parse_timestamp",
    "Unix timestamp of last successful parse"
)

last_write_timestamp = Gauge(
    "boltiq_last_write_timestamp",
    "Unix timestamp of last successful InfluxDB write"
)


def record_parse(format_type: str, success: bool, duration: float) -> None:
    """Record parse metrics."""
    status = "success" if success else "error"
    trades_parsed_total.labels(format=format_type, status=status).inc()
    parse_duration_seconds.labels(format=format_type).observe(duration)
    if success:
        import time
        last_parse_timestamp.set(time.time())


def record_validate(valid_count: int, invalid_count: int, duration: float) -> None:
    """Record validation metrics."""
    trades_validated_total.labels(status="valid").inc(valid_count)
    trades_validated_total.labels(status="invalid").inc(invalid_count)
    validate_duration_seconds.observe(duration)


def record_write(success: bool, count: int, duration: float) -> None:
    """Record write metrics."""
    status = "success" if success else "error"
    trades_written_total.labels(status=status).inc(count)
    write_duration_seconds.observe(duration)
    if success:
        import time
        last_write_timestamp.set(time.time())


def record_quarantine(count: int) -> None:
    """Record quarantine metrics."""
    trades_quarantined_total.inc(count)


def get_metrics() -> bytes:
    """Get Prometheus metrics in text format."""
    return generate_latest()


def get_content_type() -> str:
    """Get Prometheus content type."""
    return CONTENT_TYPE_LATEST
