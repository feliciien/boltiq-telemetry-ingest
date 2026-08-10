"""Line protocol formatter for InfluxDB."""

from typing import Any, Dict


def format_trade_line(trade: Dict[str, Any], account: str) -> str:
    """Format a trade as InfluxDB line protocol.

    Args:
        trade: Dictionary representing a trade.
        account: Account identifier.

    Returns:
        Line protocol string.
    """
    # Measurement name
    measurement = "trade"

    # Tags (indexed fields)
    tags = [
        f"symbol={trade['symbol']}",
        f"direction={trade['direction']}",
        f"magic_number={trade['magic_number']}",
        f"account={account}",
    ]

    # Fields (non-indexed values) - format floats with two decimal places
    def format_float(value: float) -> str:
        return f"{value:.2f}"

    fields = [
        f"entry_price={format_float(trade['entry_price'])}",
        f"exit_price={format_float(trade['exit_price'])}",
        f"lot_size={format_float(trade['lot_size'])}",
        f"pnl_usd={format_float(trade['pnl_usd'])}",
        f"commission_usd={format_float(trade['commission_usd'])}",
        f"swap_usd={format_float(trade['swap_usd'])}",
    ]

    # Timestamp in nanoseconds (from exit_time)
    # We assume exit_time is in ISO format
    timestamp = _parse_timestamp(trade["exit_time"])

    # Build line protocol
    tag_str = ",".join(tags)
    field_str = ",".join(fields)

    return f"{measurement},{tag_str} {field_str} {timestamp}"

def _parse_timestamp(time_str: str) -> int:
    """Parse ISO timestamp string to nanoseconds since epoch."""
    from datetime import datetime

    # Try parsing with various formats
    formats = [
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%M:%S.%f",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
    ]

    for fmt in formats:
        try:
            dt = datetime.strptime(time_str, fmt)
            return int(dt.timestamp() * 1_000_000_000)
        except ValueError:
            continue

    # If all formats fail, return current time as fallback
    return int(datetime.utcnow().timestamp() * 1_000_000_000)
