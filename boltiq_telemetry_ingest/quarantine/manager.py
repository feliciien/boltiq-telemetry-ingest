"""Quarantine manager for telemetry ingest."""

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


class QuarantineManager:
    """Manages quarantining of invalid trades."""

    def __init__(self, base_dir: str | Path):
        """Initialize the quarantine manager.

        Args:
            base_dir: Base directory for quarantine files.
        """
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def quarantine_trades(
        self, source_file: str | Path, invalid_trades: List[Dict[str, Any]]
    ) -> None:
        """Quarantine invalid trades from a source file.

        Args:
            source_file: Path to the source file (for naming).
            invalid_trades: List of invalid trade dictionaries.
        """
        if not invalid_trades:
            return

        # Create a timestamp for the quarantine files
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        source_name = Path(source_file).stem

        # Define file paths
        jsonl_path = self.base_dir / f"{source_name}_{timestamp}.jsonl"
        csv_path = self.base_dir / f"{source_name}_{timestamp}.csv"

        # Write JSONL file (one JSON object per line)
        with jsonl_path.open("w", encoding="utf-8") as f:
            for trade in invalid_trades:
                f.write(json.dumps(trade) + "\n")

        # Write CSV file
        if invalid_trades:
            # Get all keys from the first trade to use as header
            fieldnames = list(invalid_trades[0].keys())
            with csv_path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(invalid_trades)
