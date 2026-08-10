"""InfluxDB writer for telemetry ingest."""

import os
import logging
from typing import List, Union

logger = logging.getLogger(__name__)

try:
    from influxdb_client import InfluxDBClient, Point, WritePrecision
    from influxdb_client.client.write_api import SYNCHRONOUS
    _influxdb_available = True
except ImportError:
    _influxdb_available = False
    InfluxDBClient = None  # type: ignore
    Point = None  # type: ignore
    WritePrecision = None  # type: ignore
    SYNCHRONOUS = None  # type: ignore


class InfluxWriter:
    """Writes telemetry data to InfluxDB."""

    def __init__(
        self,
        url: str | None = None,
        token: str | None = None,
        org: str | None = None,
        bucket: str | None = None,
    ):
        """Initialize the InfluxDB writer.

        Args:
            url: InfluxDB URL. If not provided, reads from INFLUX_URL env var.
            token: InfluxDB token. If not provided, reads from INFLUX_TOKEN env var.
            org: InfluxDB organization. If not provided, reads from INFLUX_ORG env var.
            bucket: InfluxDB bucket. If not provided, reads from INFLUX_BUCKET env var.
        """
        self.url = url or os.getenv("INFLUX_URL")
        self.token = token or os.getenv("INFLUX_TOKEN")
        self.org = org or os.getenv("INFLUX_ORG")
        self.bucket = bucket or os.getenv("INFLUX_BUCKET")

        self._client = None
        self._write_api = None

        if _influxdb_available and all([self.url, self.token, self.org, self.bucket]):
            try:
                self._client = InfluxDBClient(url=self.url, token=self.token, org=self.org)
                self._write_api = self._client.write_api(write_options=SYNCHRONOUS)
                logger.info("InfluxDB writer initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize InfluxDB client: {e}")
                self._client = None
                self._write_api = None
        else:
            if not _influxdb_available:
                logger.warning(
                    "influxdb-client package not installed. InfluxDB writing is disabled. "
                    "Install it with: pip install influxdb-client"
                )
            else:
                missing = []
                if not self.url:
                    missing.append("INFLUX_URL")
                if not self.token:
                    missing.append("INFLUX_TOKEN")
                if not self.org:
                    missing.append("INFLUX_ORG")
                if not self.bucket:
                    missing.append("INFLUX_BUCKET")
                logger.warning(
                    f"InfluxDB configuration incomplete. Missing: {', '.join(missing)}. "
                    "InfluxDB writing is disabled."
                )

    def write_line_protocol(self, line: str) -> bool:
        """Write a single line protocol string to InfluxDB.

        Args:
            line: Line protocol string to write.

        Returns:
            True if write was successful, False otherwise.
        """
        if not self.is_enabled():
            logger.debug("InfluxDB writer is disabled, skipping write")
            return False

        try:
            self._write_api.write(bucket=self.bucket, record=line)
            logger.debug(f"Wrote line to InfluxDB: {line[:100]}...")
            return True
        except Exception as e:
            logger.error(f"Failed to write to InfluxDB: {e}")
            return False

    def write_line_protocols(self, lines: List[str]) -> int:
        """Write multiple line protocol strings to InfluxDB.

        Args:
            lines: List of line protocol strings to write.

        Returns:
            Number of lines successfully written.
        """
        if not self.is_enabled():
            logger.debug("InfluxDB writer is disabled, skipping writes")
            return 0

        successful = 0
        for line in lines:
            if self.write_line_protocol(line):
                successful += 1
        return successful

    def is_enabled(self) -> bool:
        """Check if the writer is enabled and ready to write.

        Returns:
            True if the writer is enabled, False otherwise.
        """
        return _influxdb_available and self._write_api is not None

    def close(self) -> None:
        """Close the InfluxDB client connection."""
        if self._client:
            self._client.close()
            self._client = None
            self._write_api = None
