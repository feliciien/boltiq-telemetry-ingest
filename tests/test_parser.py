"""Tests for the parser module."""

import csv
import tempfile
from pathlib import Path

import pytest

from boltiq_telemetry_ingest.parser.csv_parser import parse_csv
from boltiq_telemetry_ingest.parser.xlsx_parser import parse_xlsx


def test_parse_csv():
    """Test parsing a CSV file."""
    # Create a temporary CSV file
    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "symbol", "direction", "entry_time", "exit_time",
                "entry_price", "exit_price", "lot_size",
                "pnl_usd", "commission_usd", "swap_usd", "magic_number"
            ]
        )
        writer.writeheader()
        writer.writerow({
            "symbol": "XAUUSD",
            "direction": "BUY",
            "entry_time": "2026-07-01T08:15:00Z",
            "exit_time": "2026-07-01T11:40:00Z",
            "entry_price": "2354.12",
            "exit_price": "2361.80",
            "lot_size": "0.10",
            "pnl_usd": "76.80",
            "commission_usd": "-0.60",
            "swap_usd": "0.00",
            "magic_number": "1001"
        })
        temp_path = f.name

    try:
        trades = parse_csv(temp_path)
        assert len(trades) == 1
        trade = trades[0]
        assert trade["symbol"] == "XAUUSD"
        assert trade["direction"] == "BUY"
        assert trade["entry_time"] == "2026-07-01T08:15:00Z"
        assert trade["exit_time"] == "2026-07-01T11:40:00Z"
        assert trade["entry_price"] == 2354.12
        assert trade["exit_price"] == 2361.80
        assert trade["lot_size"] == 0.10
        assert trade["pnl_usd"] == 76.80
        assert trade["commission_usd"] == -0.60
        assert trade["swap_usd"] == 0.00
        assert trade["magic_number"] == 1001
    finally:
        Path(temp_path).unlink()


def test_parse_csv_empty():
    """Test parsing an empty CSV file."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "symbol", "direction", "entry_time", "exit_time",
                "entry_price", "exit_price", "lot_size",
                "pnl_usd", "commission_usd", "swap_usd", "magic_number"
            ]
        )
        writer.writeheader()
        temp_path = f.name

    try:
        trades = parse_csv(temp_path)
        assert len(trades) == 0
    finally:
        Path(temp_path).unlink()


def test_parse_xlsx_not_installed(monkeypatch):
    """Test that parse_xlsx raises ImportError when openpyxl is not installed."""
    monkeypatch.setattr("boltiq_telemetry_ingest.parser.xlsx_parser.load_workbook", None)
    
    with pytest.raises(ImportError, match="openpyxl is required"):
        parse_xlsx("dummy.xlsx")
