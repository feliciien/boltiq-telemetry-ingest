# How to run it

The [README](README.md) covers installation and options. This page has two recipes.

## Load a daily export and keep the rejects apart

```bash
export INFLUX_URL=http://localhost:8086
export INFLUX_TOKEN=your-token
export INFLUX_ORG=your-org
export INFLUX_BUCKET=telemetry
export BOLTIQ_API_KEYS="your-key:daily-job:ingest"
export BOLTIQ_API_KEY="your-key"

python -m boltiq_telemetry_ingest.cli daily_trades.csv demo-account \
    --quarantine-dir ./quarantine || echo "Not everything was written: read the log"
```

The exit code is 0 only when every valid trade was written. Rejected trades do
not change it: check the quarantine folder.

## Save line protocol to a file

Logs go to stderr, so stdout contains only line protocol:

```bash
python -m boltiq_telemetry_ingest.cli daily_trades.xlsx demo-account --dry-run > trades.lp
```
