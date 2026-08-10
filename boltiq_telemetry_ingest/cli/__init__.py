"""CLI module for telemetry ingest."""

import argparse
import logging
import sys
from pathlib import Path

from ..parser.csv_parser import parse_csv
from ..parser.xlsx_parser import parse_xlsx
from ..validator.trade_validator import validate_trade
from ..quarantine.manager import QuarantineManager
from ..line_protocol.formatter import format_trade_line
from ..influx_writer.writer import InfluxWriter

logger = logging.getLogger(__name__)


def setup_logging(verbose: bool = False) -> None:
    """Setup logging configuration."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )


def main() -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Ingest trade telemetry data into InfluxDB."
    )
    parser.add_argument(
        "source",
        type=str,
        help="Path to the source file (CSV or XLSX).",
    )
    parser.add_argument(
        "account",
        type=str,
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

    args = parser.parse_args()

    setup_logging(args.verbose)

    source_path = Path(args.source)
    if not source_path.exists():
        logger.error(f"Source file not found: {source_path}")
        sys.exit(1)

    # Determine file type and parse
    if source_path.suffix.lower() == ".csv":
        trades = parse_csv(source_path)
    elif source_path.suffix.lower() in (".xlsx", ".xls"):
        trades = parse_xlsx(source_path)
    else:
        logger.error(
            f"Unsupported file type: {source_path.suffix}. Supported types: .csv, .xlsx, .xls"
        )
        sys.exit(1)

    logger.info(f"Parsed {len(trades)} trades from {source_path}")

    # Validate trades
    valid_trades = []
    invalid_trades = []
    for trade in trades:
        result = validate_trade(trade)
        if result.is_valid:
            valid_trades.append(result.trade)
        else:
            invalid_trades.append(result.trade)
            logger.debug(f"Invalid trade: {result.errors}")

    logger.info(f"Valid trades: {len(valid_trades)}, Invalid trades: {len(invalid_trades)}")

    # Quarantine invalid trades
    if invalid_trades:
        quarantine_dir = args.quarantine_dir or source_path.parent
        quarantine_manager = QuarantineManager(quarantine_dir)
        quarantine_manager.quarantine_trades(source_path, invalid_trades)
        logger.info(
            f"Quarantined {len(invalid_trades)} invalid trades to {quarantine_dir}"
        )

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
    writer = InfluxWriter()
    if writer.is_enabled():
        written = writer.write_line_protocols(lines)
        logger.info(f"Successfully wrote {written} lines to InfluxDB.")
        writer.close()
    else:
        logger.warning(
            "InfluxDB writer is not enabled. No data written. "
            "Check configuration or enable dry-run mode to see output."
        )
        # Still print the lines for debugging if verbose
        if args.verbose:
            logger.info("Line protocol lines (not written due to disabled InfluxDB):")
            for line in lines:
                print(line)


if __name__ == "__main__":
    main()
