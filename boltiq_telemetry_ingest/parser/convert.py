"""Cell conversion shared by the CSV and XLSX parsers.

A value that cannot be converted is returned unchanged, so the validator can
reject that one trade with a clear reason instead of the whole file failing.
Blank cells become ``None``; they are never turned into 0.
"""

from datetime import datetime, timezone
from typing import Any, Mapping

TEXT_FIELDS = ("symbol", "direction")
TIME_FIELDS = ("entry_time", "exit_time")
FLOAT_FIELDS = (
    "entry_price", "exit_price", "lot_size",
    "pnl_usd", "commission_usd", "swap_usd",
)


def _is_blank(value: Any) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def _to_text(value: Any) -> Any:
    return None if _is_blank(value) else str(value).strip()


def _to_time(value: Any) -> Any:
    # Excel stores real date cells as datetime objects without a time zone.
    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.isoformat()
    return _to_text(value)


def _to_float(value: Any) -> Any:
    if _is_blank(value):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return value


def _to_int(value: Any) -> Any:
    if _is_blank(value):
        return None
    try:
        number = float(value)
        return int(number) if number.is_integer() else value
    except (TypeError, ValueError, OverflowError):
        return value


def to_trade(row: Mapping[str, Any]) -> dict[str, Any]:
    """Convert one raw row into a trade dictionary."""
    trade: dict[str, Any] = {name: _to_text(row.get(name)) for name in TEXT_FIELDS}
    trade.update({name: _to_time(row.get(name)) for name in TIME_FIELDS})
    trade.update({name: _to_float(row.get(name)) for name in FLOAT_FIELDS})
    trade["magic_number"] = _to_int(row.get("magic_number"))
    return trade
