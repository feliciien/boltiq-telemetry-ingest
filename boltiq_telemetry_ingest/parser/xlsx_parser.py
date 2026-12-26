"""XLSX parser for telemetry data."""

try:
    from openpyxl import load_workbook
except ImportError:
    load_workbook = None

from pathlib import Path
from typing import Any

from .convert import to_trade


def parse_xlsx(file_path: str | Path) -> list[dict[str, Any]]:
    """Parse the first sheet of an XLSX file into trade dictionaries."""
    if load_workbook is None:
        raise ImportError(
            "openpyxl is required to parse XLSX files. "
            "Install it with: pip install openpyxl"
        )

    workbook = load_workbook(Path(file_path), read_only=True, data_only=True)
    try:
        rows = workbook.active.iter_rows(values_only=True)
        header = next(rows, None)
        if header is None:
            return []
        return [
            to_trade(dict(zip(header, row)))
            for row in rows
            if any(cell is not None for cell in row)
        ]
    finally:
        workbook.close()
