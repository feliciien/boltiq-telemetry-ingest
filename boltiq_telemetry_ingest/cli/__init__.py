"""CLI module for telemetry ingest."""

import argparse
import logging
import os
import sys
import time
from pathlib import Path

from ..parser.csv_parser import parse_csv
from ..parser.xlsx_parser import parse_xlsx
from ..validator.trade_validator import validate_trade
from ..quarantine.manager import QuarantineManager
from ..line_protocol.formatter import format_trade_line
from ..influx_writer.writer import InfluxWriter
from ..metrics import (
    record_parse, record_validate, record_write, record_quarantine, get_metrics
)
from ..auth import auth_manager

logger = logging.getLogger(__name__)


def setup_logging(verbose: bool = False) -> None:
    """Setup logging configuration."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler(sys.stderr)],
    )


def main() -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Ingest trade telemetry data into InfluxDB.",
        add_help=False  # We'll handle help manually to allow --metrics without args
    )
    parser.add_argument(
        "source",
        type=str,
        nargs="?",  # Optional when --metrics is used
        help="Path to the source file (CSV or XLSX).",
    )
    parser.add_argument(
        "account",
        type=str,
        nargs="?",  # Optional when --metrics is used
        help="Account identifier for the trades.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Parse and format trades but do not write to InfluxDB.",
    )
    parser.add_argument(
        "--quarantine-dir",
        type=str,
        default=None,
        help="Directory to store quarantined files. If not provided, uses the source file's directory.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging.",
    )
    parser.add_argument(
        "--metrics",
        action="store_true",
        help="Output Prometheus metrics and exit.",
    )
    parser.add_argument(
        "-h", "--help",
        action="help",
        help="Show this help message and exit.",
    )

    args = parser.parse_args()

    setup_logging(args.verbose)

    # Handle metrics endpoint (doesn't require source/account)
    if args.metrics:
        print(get_metrics().decode(), end="")
        sys.exit(0)

    # Validate required arguments for normal operation
    if not args.source or not args.account:
        parser.error("the following arguments are required: source, account")

    # Check authentication (skip for dry-run and metrics)
    if not args.dry_run:
        api_key = os.getenv("BOLTIQ_API_KEY")
        if not api_key:
            logger.error("API key required. Set BOLTIQ_API_KEY environment variable.")
            sys.exit(1)
        
        if not auth_manager.verify_key(api_key, "ingest"):
            logger.error("Invalid or expired API key, or insufficient permissions.")
            sys.exit(1)

    source_path = Path(args.source)
    if not source_path.exists():
        logger.error(f"Source file not found: {source_path}")
        sys.exit(1)

    # Determine file type and parse
    format_type = "csv" if source_path.suffix.lower() == ".csv" else "xlsx"
    parse_start = time.time()
    
    try:
        if source_path.suffix.lower() == ".csv":
            trades = parse_csv(source_path)
        elif source_path.suffix.lower() in (".xlsx", ".xls"):
            trades = parse_xlsx(source_path)
        else:
            logger.error(
                f"Unsupported file type: {source_path.suffix}. Supported types: .csv, .xlsx, .xls"
            )
            sys.exit(1)
        
        parse_duration = time.time() - parse_start
        record_parse(format_type, True, parse_duration)
    except Exception as e:
        parse_duration = time.time() - parse_start
        record_parse(format_type, False, parse_duration)
        logger.error(f"Failed to parse file: {e}")
        sys.exit(1)

    logger.info(f"Parsed {len(trades)} trades from {source_path}")

    # Validate trades
    validate_start = time.time()
    valid_trades = []
    invalid_trades = []
    for trade in trades:
        result = validate_trade(trade)
        if result.is_valid:
            valid_trades.append(result.trade)
        else:
            invalid_trades.append({**trade, "errors": "; ".join(result.errors)})
            logger.debug(f"Invalid trade: {result.errors}")
    
    validate_duration = time.time() - validate_start
    record_validate(len(valid_trades), len(invalid_trades), validate_duration)

    logger.info(f"Valid trades: {len(valid_trades)}, Invalid trades: {len(invalid_trades)}")

    # Quarantine invalid trades
    if invalid_trades:
        quarantine_dir = args.quarantine_dir or source_path.parent
        quarantine_manager = QuarantineManager(quarantine_dir)
        quarantine_manager.quarantine_trades(source_path, invalid_trades)
        logger.info(
            f"Quarantined {len(invalid_trades)} invalid trades to {quarantine_dir}"
        )
        record_quarantine(len(invalid_trades))

    if not valid_trades:
        logger.warning("No valid trades to process.")
        sys.exit(0)

    # Format valid trades as line protocol
    lines = []
    for trade in valid_trades:
        line = format_trade_line(trade, args.account)
        lines.append(line)

    logger.info(f"Formatted {len(lines)} trades as line protocol.")

    if args.dry_run:
        logger.info("Dry run mode: printing line protocol lines to stdout:")
        for line in lines:
            print(line)
        sys.exit(0)

    # Write to InfluxDB
    write_start = time.time()
    writer = InfluxWriter()
    if writer.is_enabled():
        written = writer.write_line_protocols(lines)
        write_duration = time.time() - write_start
        writer.close()
        failed = len(lines) - written
        if failed:
            record_write(False, failed, write_duration)
            logger.error(f"Wrote {written} of {len(lines)} lines; {failed} failed.")
            sys.exit(1)
        record_write(True, written, write_duration)
        logger.info(f"Successfully wrote {written} lines to InfluxDB.")
    else:
        write_duration = time.time() - write_start
        record_write(False, 0, write_duration)
        logger.error(
            "InfluxDB writer is not enabled. No data written. "
            "Check configuration or enable dry-run mode to see output."
        )
        # Still print the lines for debugging if verbose
        if args.verbose:
            logger.info("Line protocol lines (not written due to disabled InfluxDB):")
            for line in lines:
                print(line)
        sys.exit(1)


if __name__ == "__main__":
    main()
