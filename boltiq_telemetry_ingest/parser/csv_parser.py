"""CSV parser for telemetry data."""

import csv
from pathlib import Path
from typing import Any


def parse_csv(file_path: str | Path) -> list[dict[str, Any]]:
    """Parse a CSV file and return list of trade dictionaries."""
    path = Path(file_path)
    trades = []
    
    with path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Convert numeric fields
            trade = {
                "symbol": row.get("symbol", ""),
                "direction": row.get("direction", ""),
                "entry_time": row.get("entry_time", ""),
                "exit_time": row.get("exit_time", ""),
                "entry_price": float(row.get("entry_price", 0)),
                "exit_price": float(row.get("exit_price", 0)),
                "lot_size": float(row.get("lot_size", 0)),
                "pnl_usd": float(row.get("pnl_usd", 0)),
                "commission_usd": float(row.get("commission_usd", 0)),
                "swap_usd": float(row.get("swap_usd", 0)),
                "magic_number": int(row.get("magic_number", 0)),
            }
            trades.append(trade)
    
    return trades
