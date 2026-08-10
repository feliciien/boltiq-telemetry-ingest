# BoltIQ Telemetry Ingest

Telemetry ingest module for BoltIQ — parses trade data from CSV/XLSX, validates, formats as InfluxDB line protocol, and writes to InfluxDB.

## Features

- **Parse** CSV and XLSX trade files
- **Validate** trade data with comprehensive checks
- **Format** trades as InfluxDB line protocol
- **Quarantine** invalid trades to timestamped JSONL/CSV files
- **Write** to InfluxDB (optional, requires `influxdb-client` package)
- **CLI** for easy integration into pipelines

## Installation

```bash
pip install -r requirements.txt
# Optional: for InfluxDB writing
pip install influxdb-client
```

## Quick Start

```bash
# Dry run - parse, validate, and print line protocol (no InfluxDB write)
python -m boltiq_telemetry_ingest.cli tests/fixtures/sample_trades.csv ftuk-7374 --dry-run

# With InfluxDB (requires configuration)
export INFLUX_URL=http://localhost:8086
export INFLUX_TOKEN=my-token
export INFLUX_ORG=my-org
export INFLUX_BUCKET=my-bucket
python -m boltiq_telemetry_ingest.cli tests/fixtures/sample_trades.csv ftuk-7374
```

## CLI Usage

```bash
python -m boltiq_telemetry_ingest.cli SOURCE ACCOUNT [OPTIONS]

Arguments:
  SOURCE          Path to the source file (CSV or XLSX)
  ACCOUNT         Account identifier for the trades

Options:
  --dry-run       Parse and format trades but do not write to InfluxDB
  --quarantine-dir DIR  Directory to store quarantined files
  --verbose       Enable verbose logging
```

## Configuration

InfluxDB configuration via environment variables:

| Variable | Description |
|----------|-------------|
| `INFLUX_URL` | InfluxDB URL (e.g., `http://localhost:8086`) |
| `INFLUX_TOKEN` | InfluxDB authentication token |
| `INFLUX_ORG` | InfluxDB organization |
| `INFLUX_BUCKET` | InfluxDB bucket name |

## Trade Data Format

The module expects trade data with the following fields:

| Field | Type | Description |
|-------|------|-------------|
| `symbol` | string | Trading symbol (e.g., `XAUUSD`, `EURUSD`) |
| `direction` | string | Trade direction: `BUY` or `SELL` |
| `entry_time` | string | Entry timestamp (ISO 8601) |
| `exit_time` | string | Exit timestamp (ISO 8601) |
| `entry_price` | number | Entry price |
| `exit_price` | number | Exit price |
| `lot_size` | number | Lot size (must be > 0) |
| `pnl_usd` | number | Profit/loss in USD |
| `commission_usd` | number | Commission in USD |
| `swap_usd` | number | Swap in USD |
| `magic_number` | integer | Magic number (strategy identifier) |

## Quarantine

Invalid trades are quarantined to `<quarantine_dir>/<source_file>_<timestamp>.jsonl` and `.csv` files.

## Testing

```bash
# Run all tests
python -m pytest

# Run with coverage
python -m pytest --cov=boltiq_telemetry_ingest
```

## Architecture

```
boltiq_telemetry_ingest/
├── parser/          # CSV and XLSX parsing
├── validator/       # Trade validation
├── line_protocol/   # InfluxDB line protocol formatting
├── quarantine/      # Invalid trade quarantine
├── influx_writer/   # InfluxDB writing
└── cli/             # Command-line interface
```

## License

Proprietary — BoltIQ Capital / WorkFusionApp Inc.
