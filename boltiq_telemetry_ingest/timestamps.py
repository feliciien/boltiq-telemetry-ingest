"""Timestamp parsing. Times without a time zone are treated as UTC."""

from datetime import datetime, timedelta, timezone

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def parse_utc(value: str) -> datetime:
    """Parse an ISO 8601 string. Raises ValueError if it is not a valid time."""
    text = value.strip()
    if text[-1:] in ("Z", "z"):
        text = text[:-1] + "+00:00"
    parsed = datetime.fromisoformat(text)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def to_epoch_ns(value: str) -> int:
    """Return nanoseconds since the Unix epoch, using exact integer maths."""
    return (parse_utc(value) - _EPOCH) // timedelta(microseconds=1) * 1000
