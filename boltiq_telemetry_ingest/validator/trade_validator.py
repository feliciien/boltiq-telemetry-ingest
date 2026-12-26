"""Validator for telemetry trade data."""

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from ..timestamps import parse_utc


@dataclass
class ValidationResult:
    """Result of validating a trade."""
    is_valid: bool = True
    errors: List[str] = field(default_factory=list)
    trade: Optional[Dict[str, Any]] = None

    def add_error(self, message: str) -> None:
        """Add an error message and mark as invalid."""
        self.errors.append(message)
        self.is_valid = False


def _is_number(value: Any) -> bool:
    """True for a finite int or float. NaN, infinity and booleans are rejected."""
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def validate_trade(trade: Dict[str, Any]) -> ValidationResult:
    """Validate a single trade dictionary.

    Args:
        trade: Dictionary representing a trade.

    Returns:
        ValidationResult: Result of validation.
    """
    result = ValidationResult(trade=trade)

    # Required fields
    required_fields = [
        "symbol", "direction", "entry_time", "exit_time",
        "entry_price", "exit_price", "lot_size",
        "pnl_usd", "commission_usd", "swap_usd", "magic_number"
    ]

    for name in required_fields:
        if name not in trade:
            result.add_error(f"Missing required field: {name}")
            # If missing, we can't validate further for this field
            continue

        value = trade[name]
        if value is None or (isinstance(value, str) and value.strip() == ""):
            result.add_error(f"Field '{name}' is empty or null")

    # If we have missing fields, we might skip type validation for those
    if not result.is_valid:
        return result

    # Type and value validation
    try:
        # Symbol and direction should be strings
        if not isinstance(trade["symbol"], str):
            result.add_error("Field 'symbol' must be a string")
        if not isinstance(trade["direction"], str):
            result.add_error("Field 'direction' must be a string")

        # Direction should be either BUY or SELL
        if trade["direction"].upper() not in ("BUY", "SELL"):
            result.add_error("Field 'direction' must be either 'BUY' or 'SELL'")

        # Times must be readable, and a trade cannot close before it opens
        times = {}
        for name in ["entry_time", "exit_time"]:
            try:
                times[name] = parse_utc(trade[name])
            except (AttributeError, TypeError, ValueError):
                result.add_error(f"Field '{name}' must be an ISO 8601 time")
        if len(times) == 2 and times["exit_time"] < times["entry_time"]:
            result.add_error("Field 'exit_time' is before 'entry_time'")

        # Prices and lot size should be numeric and non-negative (lot size > 0)
        for name in ["entry_price", "exit_price", "lot_size"]:
            value = trade[name]
            if not _is_number(value):
                result.add_error(f"Field '{name}' must be a number")
            elif value < 0:
                result.add_error(f"Field '{name}' must be non-negative")
        if _is_number(trade["lot_size"]) and trade["lot_size"] <= 0:
            result.add_error("Field 'lot_size' must be greater than zero")

        # PnL, commission, swap can be any number (positive or negative)
        for name in ["pnl_usd", "commission_usd", "swap_usd"]:
            if not _is_number(trade[name]):
                result.add_error(f"Field '{name}' must be a number")

        # Magic number should be an integer
        if not isinstance(trade["magic_number"], int):
            result.add_error("Field 'magic_number' must be an integer")

    except (TypeError, ValueError) as e:
        result.add_error(f"Validation error: {str(e)}")

    return result
