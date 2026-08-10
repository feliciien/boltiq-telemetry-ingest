"""XLSX parser for telemetry data."""

try:
    from openpyxl import load_workbook
except ImportError:
    load_workbook = None

from pathlib import Path
from typing import Any, List


def parse_xlsx(file_path: str | Path) -> List[dict[str, Any]]:
    """Parse an XLSX file and return list of trade dictionaries."""
    if load_workbook is None:
        raise ImportError(
            "openpyxl is required to parse XLSX files. "
            "Install it with: pip install openpyxl"
        )

    path = Path(file_path)
    workbook = load_workbook(path, read_only=True)
    sheet = workbook.active

    # Get header from first row
    header = [cell.value for cell in sheet[1]]
    trades = []

    for row in sheet.iter_rows(min_row=2, values_only=True):
        trade = dict(zip(header, row))
        # Convert numeric fields, handling None/empty values
        trade = {
            "symbol": str(trade.get("symbol", "")),
            "direction": str(trade.get("direction", "")),
            "entry_time": str(trade.get("entry_time", "")),
            "exit_time": str(trade.get("exit_time", "")),
            "entry_price": float(trade.get("entry_price", 0) or 0),
            "exit_price": float(trade.get("exit_price", 0) or 0),
            "lot_size": float(trade.get("lot_size", 0) or 0),
            "pnl_usd": float(trade.get("pnl_usd", 0) or 0),
            "commission_usd": float(trade.get("commission_usd", 0) or 0),
            "swap_usd": float(trade.get("swap_usd", 0) or 0),
            "magic_number": int(trade.get("magic_number", 0) or 0),
        }
        trades.append(trade)

    workbook.close()
    return trades
