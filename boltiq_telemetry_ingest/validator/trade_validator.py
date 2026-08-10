"""Validator for telemetry trade data."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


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

    for field in required_fields:
        if field not in trade:
            result.add_error(f"Missing required field: {field}")
            # If missing, we can't validate further for this field
            continue

        value = trade[field]
        if value is None or (isinstance(value, str) and value.strip() == ""):
            result.add_error(f"Field '{field}' is empty or null")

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

        # Times should be strings (we assume ISO format, but we just check they are strings)
        if not isinstance(trade["entry_time"], str):
            result.add_error("Field 'entry_time' must be a string")
        if not isinstance(trade["exit_time"], str):
            result.add_error("Field 'exit_time' must be a string")

        # Prices and lot size should be numeric and non-negative (lot size > 0)
        for field in ["entry_price", "exit_price", "lot_size"]:
            value = trade[field]
            if not isinstance(value, (int, float)):
                result.add_error(f"Field '{field}' must be a number")
            elif value < 0:
                result.add_error(f"Field '{field}' must be non-negative")
        if trade["lot_size"] <= 0:
            result.add_error("Field 'lot_size' must be greater than zero")

        # PnL, commission, swap can be any number (positive or negative)
        for field in ["pnl_usd", "commission_usd", "swap_usd"]:
            if not isinstance(trade[field], (int, float)):
                result.add_error(f"Field '{field}' must be a number")

        # Magic number should be an integer
        if not isinstance(trade["magic_number"], int):
            result.add_error("Field 'magic_number' must be an integer")

    except (TypeError, ValueError) as e:
        result.add_error(f"Validation error: {str(e)}")

    return result
