"""Regression tests: each covers a case that used to be handled wrongly."""

import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest
from openpyxl import Workbook

from boltiq_telemetry_ingest.line_protocol.formatter import format_trade_line
from boltiq_telemetry_ingest.parser.csv_parser import parse_csv
from boltiq_telemetry_ingest.parser.xlsx_parser import parse_xlsx
from boltiq_telemetry_ingest.validator.trade_validator import validate_trade

FIXTURES = Path(__file__).resolve().parent / "fixtures"
TRADE = {
    "symbol": "EURUSD", "direction": "BUY",
    "entry_time": "2026-07-01T09:00:00Z", "exit_time": "2026-07-01T10:00:00Z",
    "entry_price": 1.08503, "exit_price": 1.087, "lot_size": 0.5,
    "pnl_usd": 98.5, "commission_usd": -0.5, "swap_usd": 0.0, "magic_number": 2002,
}


def run_cli(*args, env=None):
    return subprocess.run(
        [sys.executable, "-m", "boltiq_telemetry_ingest.cli", *map(str, args)],
        env=env, capture_output=True, text=True, timeout=60,
    )


def test_forex_prices_keep_full_precision():
    assert "entry_price=1.08503,exit_price=1.087," in format_trade_line(TRADE, "demo")


def test_exit_time_is_read_as_utc():
    assert format_trade_line(TRADE, "demo").endswith(" 1782900000000000000")
    offset = {**TRADE, "exit_time": "2026-07-01T12:00:00+02:00"}
    assert format_trade_line(offset, "demo").endswith(" 1782900000000000000")


def test_tag_separators_are_escaped():
    line = format_trade_line({**TRADE, "symbol": "US 500,cash"}, "my=account")
    assert "symbol=US\\ 500\\,cash," in line
    assert "account=my\\=account " in line


@pytest.mark.parametrize("change", [
    {"exit_time": "yesterday"},
    {"exit_time": "2026-07-01T08:00:00Z"},
    {"entry_price": float("nan")},
    {"pnl_usd": float("inf")},
    {"lot_size": None},
    {"lot_size": "a lot"},
])
def test_bad_values_are_rejected(change):
    assert not validate_trade({**TRADE, **change}).is_valid


def test_one_bad_row_does_not_stop_the_file():
    trades = parse_csv(FIXTURES / "sample_malformed.csv")
    assert len(trades) == 7
    assert [validate_trade(t).is_valid for t in trades] == [True, True] + [False] * 5


def test_csv_saved_by_excel_with_bom(tmp_path):
    source = tmp_path / "bom.csv"
    source.write_bytes(b"\xef\xbb\xbf" + (FIXTURES / "sample_trades.csv").read_bytes())
    assert parse_csv(source)[0]["symbol"] == "XAUUSD"


def test_xlsx_dates_and_blank_cells(tmp_path):
    book = Workbook()
    book.active.append(list(TRADE))
    row = {**TRADE, "entry_time": datetime(2026, 7, 1, 9), "exit_time": datetime(2026, 7, 1, 10)}
    book.active.append(list(row.values()))
    book.active.append(list({**row, "entry_price": None}.values()))
    source = tmp_path / "trades.xlsx"
    book.save(source)

    good, blank = parse_xlsx(source)
    assert validate_trade(good).is_valid
    assert format_trade_line(good, "demo").endswith(" 1782900000000000000")
    assert not validate_trade(blank).is_valid


def test_dry_run_prints_only_line_protocol_and_quarantines_the_rest(tmp_path):
    result = run_cli(
        FIXTURES / "sample_malformed.csv", "demo", "--dry-run", "--quarantine-dir", tmp_path
    )
    assert result.returncode == 0
    lines = result.stdout.splitlines()
    assert len(lines) == 2 and all(line.startswith("trade,") for line in lines)
    rejected = [json.loads(x) for x in next(tmp_path.glob("*.jsonl")).read_text().splitlines()]
    assert len(rejected) == 5 and all(trade["errors"] for trade in rejected)


def test_exit_code_reports_that_nothing_was_written():
    env = {k: v for k, v in os.environ.items() if not k.startswith("INFLUX_")}
    env.update(BOLTIQ_API_KEY="k", BOLTIQ_API_KEYS="k:test:ingest")
    assert run_cli(FIXTURES / "sample_trades.csv", "demo", env=env).returncode == 1
