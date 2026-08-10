"""Tests for the validator module."""

from boltiq_telemetry_ingest.validator.trade_validator import validate_trade, ValidationResult


def test_validate_trade_valid():
    """Test validating a valid trade."""
    trade = {
        "symbol": "XAUUSD",
        "direction": "BUY",
        "entry_time": "2026-07-01T08:15:00Z",
        "exit_time": "2026-07-01T11:40:00Z",
        "entry_price": 2354.12,
        "exit_price": 2361.80,
        "lot_size": 0.10,
        "pnl_usd": 76.80,
        "commission_usd": -0.60,
        "swap_usd": 0.00,
        "magic_number": 1001
    }
    result = validate_trade(trade)
    assert result.is_valid
    assert result.errors == []
    assert result.trade == trade


def test_validate_trade_missing_field():
    """Test validating a trade with a missing field."""
    trade = {
        "symbol": "XAUUSD",
        "direction": "BUY",
        "entry_time": "2026-07-01T08:15:00Z",
        "exit_time": "2026-07-01T11:40:00Z",
        "entry_price": 2354.12,
        "exit_price": 2361.80,
        "lot_size": 0.10,
        "pnl_usd": 76.80,
        "commission_usd": -0.60,
        # missing swap_usd
        "magic_number": 1001
    }
    result = validate_trade(trade)
    assert not result.is_valid
    assert any("Missing required field: swap_usd" in error for error in result.errors)


def test_validate_trade_empty_field():
    """Test validating a trade with an empty string field."""
    trade = {
        "symbol": "",  # empty
        "direction": "BUY",
        "entry_time": "2026-07-01T08:15:00Z",
        "exit_time": "2026-07-01T11:40:00Z",
        "entry_price": 2354.12,
        "exit_price": 2361.80,
        "lot_size": 0.10,
        "pnl_usd": 76.80,
        "commission_usd": -0.60,
        "swap_usd": 0.00,
        "magic_number": 1001
    }
    result = validate_trade(trade)
    assert not result.is_valid
    assert any("Field 'symbol' is empty or null" in error for error in result.errors)


def test_validate_trade_invalid_direction():
    """Test validating a trade with an invalid direction."""
    trade = {
        "symbol": "XAUUSD",
        "direction": "INVALID",  # not BUY or SELL
        "entry_time": "2026-07-01T08:15:00Z",
        "exit_time": "2026-07-01T11:40:00Z",
        "entry_price": 2354.12,
        "exit_price": 2361.80,
        "lot_size": 0.10,
        "pnl_usd": 76.80,
        "commission_usd": -0.60,
        "swap_usd": 0.00,
        "magic_number": 1001
    }
    result = validate_trade(trade)
    assert not result.is_valid
    assert any("Field 'direction' must be either 'BUY' or 'SELL'" in error for error in result.errors)


def test_validate_trade_negative_lot_size():
    """Test validating a trade with negative lot size."""
    trade = {
        "symbol": "XAUUSD",
        "direction": "BUY",
        "entry_time": "2026-07-01T08:15:00Z",
        "exit_time": "2026-07-01T11:40:00Z",
        "entry_price": 2354.12,
        "exit_price": 2361.80,
        "lot_size": -0.10,  # negative
        "pnl_usd": 76.80,
        "commission_usd": -0.60,
        "swap_usd": 0.00,
        "magic_number": 1001
    }
    result = validate_trade(trade)
    assert not result.is_valid
    assert any("Field 'lot_size' must be non-negative" in error for error in result.errors)


def test_validate_trade_zero_lot_size():
    """Test validating a trade with zero lot size."""
    trade = {
        "symbol": "XAUUSD",
        "direction": "BUY",
        "entry_time": "2026-07-01T08:15:00Z",
        "exit_time": "2026-07-01T11:40:00Z",
        "entry_price": 2354.12,
        "exit_price": 2361.80,
        "lot_size": 0.0,  # zero
        "pnl_usd": 76.80,
        "commission_usd": -0.60,
        "swap_usd": 0.00,
        "magic_number": 1001
    }
    result = validate_trade(trade)
    assert not result.is_valid
    assert any("Field 'lot_size' must be greater than zero" in error for error in result.errors)


def test_validate_trade_non_numeric_price():
    """Test validating a trade with non-numeric price."""
    trade = {
        "symbol": "XAUUSD",
        "direction": "BUY",
        "entry_time": "2026-07-01T08:15:00Z",
        "exit_time": "2026-07-01T11:40:00Z",
        "entry_price": "not_a_number",  # string
        "exit_price": 2361.80,
        "lot_size": 0.10,
        "pnl_usd": 76.80,
        "commission_usd": -0.60,
        "swap_usd": 0.00,
        "magic_number": 1001
    }
    result = validate_trade(trade)
    assert not result.is_valid
    assert any("Field 'entry_price' must be a number" in error for error in result.errors)


def test_validate_trade_non_integer_magic():
    """Test validating a trade with non-integer magic number."""
    trade = {
        "symbol": "XAUUSD",
        "direction": "BUY",
        "entry_time": "2026-07-01T08:15:00Z",
        "exit_time": "2026-07-01T11:40:00Z",
        "entry_price": 2354.12,
        "exit_price": 2361.80,
        "lot_size": 0.10,
        "pnl_usd": 76.80,
        "commission_usd": -0.60,
        "swap_usd": 0.00,
        "magic_number": "1001"  # string instead of int
    }
    result = validate_trade(trade)
    assert not result.is_valid
    assert any("Field 'magic_number' must be an integer" in error for error in result.errors)
