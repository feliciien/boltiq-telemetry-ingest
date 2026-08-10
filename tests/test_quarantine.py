"""Tests for the quarantine module."""

import csv
import json
import os
import tempfile
from pathlib import Path

from boltiq_telemetry_ingest.quarantine.manager import QuarantineManager


def test_quarantine_trades():
    """Test quarantining invalid trades."""
    with tempfile.TemporaryDirectory() as tmpdir:
        quarantine_dir = Path(tmpdir) / "quarantine"
        quarantine_dir.mkdir()
        source_dir = Path(tmpdir) / "source"
        source_dir.mkdir()
        manager = QuarantineManager(quarantine_dir)

        source_file = source_dir / "trades.csv"
        source_file.write_text("symbol,direction\nXAUUSD,BUY\n")

        invalid_trades = [
            {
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
            },
            {
                "symbol": "EURUSD",
                "direction": "SELL",
                "entry_time": "2026-07-01T09:00:00Z",
                "exit_time": "2026-07-01T10:00:00Z",
                "entry_price": 1.0850,
                "exit_price": 1.0800,
                "lot_size": 0.5,
                "pnl_usd": 25.0,
                "commission_usd": -0.5,
                "swap_usd": 0.1,
                "magic_number": 2002
            }
        ]

        manager.quarantine_trades(source_file, invalid_trades)

        # Check that two files were created: one JSONL and one CSV
        files = list(quarantine_dir.iterdir())
        assert len(files) == 2

        jsonl_files = [f for f in files if f.suffix == ".jsonl"]
        csv_files = [f for f in files if f.suffix == ".csv"]
        assert len(jsonl_files) == 1
        assert len(csv_files) == 1

        # Check JSONL file content
        jsonl_path = jsonl_files[0]
        with jsonl_path.open("r", encoding="utf-8") as f:
            lines = f.readlines()
            assert len(lines) == 2
            trade1 = json.loads(lines[0])
            trade2 = json.loads(lines[1])
            assert trade1["symbol"] == "XAUUSD"
            assert trade2["symbol"] == "EURUSD"

        # Check CSV file content
        csv_path = csv_files[0]
        with csv_path.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            assert len(rows) == 2
            assert rows[0]["symbol"] == "XAUUSD"
            assert rows[1]["symbol"] == "EURUSD"


def test_quarantine_no_trades():
    """Test quarantining when there are no invalid trades."""
    with tempfile.TemporaryDirectory() as tmpdir:
        quarantine_dir = Path(tmpdir) / "quarantine"
        quarantine_dir.mkdir()
        source_dir = Path(tmpdir) / "source"
        source_dir.mkdir()
        manager = QuarantineManager(quarantine_dir)

        source_file = source_dir / "trades.csv"
        source_file.write_text("symbol,direction\nXAUUSD,BUY\n")

        # Quarantine an empty list
        manager.quarantine_trades(source_file, [])

        # Check that no files were created in the quarantine directory
        files = list(quarantine_dir.iterdir())
        assert len(files) == 0
