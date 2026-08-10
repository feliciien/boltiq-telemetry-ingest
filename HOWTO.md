# How to Run the BoltIQ Telemetry Ingest Module

This guide provides step-by-step instructions for running the telemetry ingest module in various scenarios.

## Prerequisites

- Python 3.10+
- pip (Python package installer)
- Optional: InfluxDB instance (for writing data)

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/feliciien/boltiq-telemetry-ingest.git
   cd boltiq-telemetry-ingest
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Optional: Install InfluxDB client if you plan to write to InfluxDB:
   ```bash
   pip install influxdb-client
   ```

## Running the Module

### Basic Usage (Dry Run)

To parse, validate, and format trades without writing to InfluxDB (useful for testing):

```bash
python -m boltiq_telemetry_ingest.cli tests/fixtures/sample_trades.csv ftuk-7374 --dry-run
```

This will output line protocol strings to stdout, such as:
```
trade,symbol=XAUUSD,direction=BUY,magic_number=1001,account=ftuk-7374 entry_price=2354.12,exit_price=2361.8,lot_size=0.1,pnl_usd=76.8,commission_usd=-0.6,swap_usd=0.0 1656656400000000000
```

### Writing to InfluxDB

1. Configure InfluxDB connection via environment variables:
   ```bash
   export INFLUX_URL=http://localhost:8086
   export INFLUX_TOKEN=your-token-here
   export INFLUX_ORG=your-org-here
   export INFLUX_BUCKET=your-bucket-here
   ```

2. Run the ingest:
   ```bash
   python -m boltiq_telemetry_ingest.cli tests/fixtures/sample_trades.csv ftuk-7374
   ```

### Specifying Quarantine Directory

By default, invalid trades are quarantined in the same directory as the source file. To specify a different directory:

```bash
python -m boltiq_telemetry_ingest.cli tests/fixtures/sample_trades.csv ftuk-7374 --quarantine-dir /tmp/quarantine
```

### Verbose Logging

To see detailed logging information:

```bash
python -m boltiq_telemetry_ingest.cli tests/fixtures/sample_trades.csv ftuk-7374 --verbose
```

## Processing Different File Types

### CSV Files

```bash
python -m boltiq_telemetry_ingest.cli path/to/trades.csv account-name
```

### XLSX Files

```bash
python -m boltiq_telemetry_ingest.cli path/to/trades.xlsx account-name
```

## Running Tests

To run the test suite:

```bash
# Run all tests
python -m pytest

# Run with verbose output
python -m pytest -v

# Run tests for a specific module
python -m pytest tests/test_parser.py

# Run with coverage report
python -m pytest --cov=boltiq_telemetry_ingest
```

## Expected Test Output

When running the full test suite, you should see output similar to:
```
=========================================================== test session starts ============================================================
platform linux -- Python 3.10.0, pytest-7.0.0, pluggy-1.0.0
rootdir: /Users/diouf/EA/boltiq-telemetry-ingest
collected 35 items

tests/test_parser.py .....                                                [  5%]
tests/test_validator.py ........                                          [ 17%]
tests/test_line_protocol.py ....                                          [ 28%]
tests/test_quarantine.py ....                                             [ 40%]
tests/test_influx_writer.py ...............                               [ 65%]
tests/test_cli.py ...............                                         [ 88%]
tests/test_integration.py ..........                                      [ 97%]

============================================================ 35 passed in 0.52s ============================================================
```

## Integration Example

Here's a complete example of how to integrate this module into a data pipeline:

```bash
#!/bin/bash
# ingest_trades.sh

# Configuration
SOURCE_FILE="/path/to/daily_trades.csv"
ACCOUNT="ftuk-7374"
QUARANTINE_DIR="/var/lib/boltiq/quarantine"
LOG_FILE="/var/log/boltiq/ingest.log"

# InfluxDB configuration (optional)
export INFLUX_URL="http://influxdb.example.com:8086"
export INFLUX_TOKEN="your-influx-token"
export INFLUX_ORG="boltiq"
export INFLUX_BUCKET="telemetry"

# Run the ingest
python -m boltiq_telemetry_ingest.cli \
    "$SOURCE_FILE" \
    "$ACCOUNT" \
    --quarantine-dir "$QUARANTINE_DIR" \
    >> "$LOG_FILE" 2>&1

# Check exit code
if [ $? -eq 0 ]; then
    echo "Ingest completed successfully"
else
    echo "Ingest failed - check $LOG_FILE for details"
fi
```

## Troubleshooting

### Common Issues

1. **Module not found errors**
   - Ensure you're running from the project root directory
   - Verify the package is installed: `pip install -e .`

2. **InfluxDB connection errors**
   - Check that all required environment variables are set
   - Verify network connectivity to your InfluxDB instance
   - Ensure the InfluxDB token has write permissions

3. **File parsing errors**
   - Verify the file format matches the expected schema
   - Check for special characters or encoding issues in the source file
   - Try running with `--verbose` to see detailed parsing logs

4. **Quarantine directory permissions**
   - Ensure the quarantine directory is writable by the process
   - Check SELinux/AppArmor restrictions if applicable

## Support

For questions or issues, please refer to the project documentation or contact the BoltIQ engineering team.
