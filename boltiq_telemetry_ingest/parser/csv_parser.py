"""CSV parser for telemetry data."""

import csv
from pathlib import Path
from typing import Any

from .convert import to_trade


def parse_csv(file_path: str | Path) -> list[dict[str, Any]]:
    """Parse a CSV file and return a list of trade dictionaries."""
    # utf-8-sig also accepts the byte-order mark that Excel adds to CSV files.
    with Path(file_path).open("r", encoding="utf-8-sig", newline="") as f:
        return [to_trade(row) for row in csv.DictReader(f)]
