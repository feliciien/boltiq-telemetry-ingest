"""Parser module for telemetry ingest."""

from .csv_parser import parse_csv
from .xlsx_parser import parse_xlsx

__all__ = ["parse_csv", "parse_xlsx"]
