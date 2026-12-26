# BoltIQ Telemetry Ingest

[![tests](https://github.com/feliciien/boltiq-telemetry-ingest/actions/workflows/tests.yml/badge.svg)](https://github.com/feliciien/boltiq-telemetry-ingest/actions/workflows/tests.yml)

A small Python command-line tool that loads trade history from CSV or Excel into
InfluxDB. It checks every trade first and sets bad rows aside with the reason, so
one broken cell never blocks the file or slips into your statistics.

```
CSV / XLSX  ->  parse  ->  validate  ->  line protocol  ->  InfluxDB
                              |
                              +-> quarantine (JSONL + CSV, with reasons)
```

## Try it in a minute

No database needed. Python 3.10 or later.

```bash
git clone https://github.com/feliciien/boltiq-telemetry-ingest.git
cd boltiq-telemetry-ingest
pip install -r requirements.txt
python -m boltiq_telemetry_ingest.cli tests/fixtures/sample_malformed.csv demo --dry-run --quarantine-dir quarantine
```

The sample file has seven rows, five of them broken on purpose. Two are printed as
line protocol and five go to `quarantine/`:

| Broken row | Reason recorded |
|---|---|
| Direction is `INVALID` | Field 'direction' must be either 'BUY' or 'SELL' |
| Entry time is `invalid_time` | Field 'entry_time' must be an ISO 8601 time |
| Entry price is `not_a_number` | Field 'entry_price' must be a number |
| Lot size is `-0.10` | Field 'lot_size' must be non-negative; must be greater than zero |
| Magic number is blank | Field 'magic_number' is empty or null |

## What it takes care of

- **Precision:** prices are written in full, so EURUSD 1.08503 stays 1.08503.
- **Time zones:** times are stored in UTC, and offsets such as `+02:00` are converted.
- **Excel:** real date cells and CSV files saved by Excel both work.
- **Missing values:** a blank price is rejected, never read as 0.
- **Automation:** logs go to stderr, and the exit code is 1 if a valid trade was not written.
- **Monitoring:** counts and durations are kept as Prometheus metrics (`--metrics`, per process).

## Usage

```
python -m boltiq_telemetry_ingest.cli SOURCE ACCOUNT [OPTIONS]
```

| Option | Effect |
|---|---|
| `--dry-run` | Print line protocol, write nothing to InfluxDB |
| `--quarantine-dir DIR` | Where rejected trades go (default: next to the source file) |
| `--verbose` | More detailed logs |
| `--metrics` | Print Prometheus metrics and exit |

To write to InfluxDB, set these variables:

| Variable | Content |
|---|---|
| `INFLUX_URL`, `INFLUX_TOKEN`, `INFLUX_ORG`, `INFLUX_BUCKET` | InfluxDB connection |
| `BOLTIQ_API_KEYS` | Allowed keys, as `key:name:permissions`, separated by `\|` |
| `BOLTIQ_API_KEY` | The key this run uses; it needs the `ingest` permission |

The key check prevents accidental writes. It does not replace InfluxDB's own access control.

## Input columns

`symbol`, `direction` (BUY or SELL), `entry_time`, `exit_time` (ISO 8601, UTC if no
offset is given), `entry_price`, `exit_price`, `lot_size` (above 0), `pnl_usd`,
`commission_usd`, `swap_usd`, `magic_number` (integer that identifies the strategy).

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

GitHub runs them on Python 3.10 and 3.13 for every push, and builds the Docker image.
The tests use a mocked InfluxDB client, not a live database.

## Code layout

| Folder | Role |
|---|---|
| `parser/` | Read CSV and XLSX, convert cells |
| `validator/` | Accept or reject each trade |
| `quarantine/` | Save rejected trades with reasons |
| `line_protocol/` | Format for InfluxDB |
| `influx_writer/` | Write to InfluxDB |
| `cli/` | Command line |

## License

Proprietary: BoltIQ Capital / WorkFusionApp, Inc. You may read the code to evaluate my work.
Built by [Felicien Diouf](https://github.com/feliciien).
