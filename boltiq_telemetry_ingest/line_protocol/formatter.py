"""Line protocol formatter for InfluxDB."""

from decimal import Decimal
from typing import Any

from ..timestamps import to_epoch_ns


def _escape_tag(value: Any) -> str:
    """Escape the characters that separate tags in line protocol."""
    text = str(value)
    for char in (",", "=", " "):
        text = text.replace(char, "\\" + char)
    return text


def _format_float(value: float) -> str:
    """Write a number with at least two decimals and no loss of precision."""
    whole, _, decimals = format(Decimal(repr(float(value))), "f").partition(".")
    return f"{whole}.{decimals.ljust(2, '0')}"


def format_trade_line(trade: dict[str, Any], account: str) -> str:
    """Format a valid trade as InfluxDB line protocol.

    The point is timestamped with the trade's exit time. Raises ValueError if
    that time cannot be read.
    """
    tags = {
        "symbol": trade["symbol"],
        "direction": trade["direction"].upper(),
        "magic_number": trade["magic_number"],
        "account": account,
    }
    fields = (
        "entry_price", "exit_price", "lot_size",
        "pnl_usd", "commission_usd", "swap_usd",
    )
    tag_text = ",".join(f"{name}={_escape_tag(value)}" for name, value in tags.items())
    field_text = ",".join(f"{name}={_format_float(trade[name])}" for name in fields)
    return f"trade,{tag_text} {field_text} {to_epoch_ns(trade['exit_time'])}"
