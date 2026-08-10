"""Tests for the line_protocol module."""

from boltiq_telemetry_ingest.line_protocol.formatter import format_trade_line


def test_format_trade_line():
    """Test formatting a trade as line protocol."""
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
    account = "ftuk-7374"
    line = format_trade_line(trade, account)
    # Check that the line contains the expected parts
    assert "trade" in line
    assert "symbol=XAUUSD" in line
    assert "direction=BUY" in line
    assert "magic_number=1001" in line
    assert "account=ftuk-7374" in line
    assert "entry_price=2354.12" in line
    assert "exit_price=2361.80" in line
    assert "lot_size=0.10" in line
    assert "pnl_usd=76.80" in line
    assert "commission_usd=-0.60" in line
    assert "swap_usd=0.00" in line
    # Check that there is a timestamp (a number at the end)
    parts = line.split()
    assert len(parts) == 3  # measurement,tags fields timestamp
    # The last part should be a timestamp (integer)
    timestamp = int(parts[2])
    assert timestamp > 0


def test_format_trade_line_sell():
    """Test formatting a SELL trade."""
    trade = {
        "symbol": "EURUSD",
        "direction": "SELL",
        "entry_time": "2026-07-01T08:15:00Z",
        "exit_time": "2026-07-01T11:40:00Z",
        "entry_price": 1.0850,
        "exit_price": 1.0800,
        "lot_size": 0.5,
        "pnl_usd": 25.0,
        "commission_usd": -0.5,
        "swap_usd": 0.1,
        "magic_number": 2002
    }
    account = "acg-6209"
    line = format_trade_line(trade, account)
    assert "symbol=EURUSD" in line
    assert "direction=SELL" in line
    assert "magic_number=2002" in line
    assert "account=acg-6209" in line
    assert "entry_price=1.08" in line  # formatted to 2 decimal places
    assert "exit_price=1.08" in line
    assert "lot_size=0.50" in line
    assert "pnl_usd=25.00" in line
    assert "commission_usd=-0.50" in line
    assert "swap_usd=0.10" in line
