"""Tests for the influx_writer module."""

import os
from unittest.mock import patch, MagicMock

import pytest

from boltiq_telemetry_ingest.influx_writer.writer import InfluxWriter


def test_influx_writer_disabled_without_package(monkeypatch):
    """Test that InfluxWriter is disabled when influxdb-client is not installed."""
    # Mock the import to simulate missing package
    monkeypatch.setattr("boltiq_telemetry_ingest.influx_writer.writer._influxdb_available", False)
    
    writer = InfluxWriter(
        url="http://localhost:8086",
        token="my-token",
        org="my-org",
        bucket="my-bucket"
    )
    assert not writer.is_enabled()


def test_influx_writer_disabled_missing_config():
    """Test that InfluxWriter is disabled when configuration is missing."""
    writer = InfluxWriter()  # No args, so all config from env (which is empty)
    assert not writer.is_enabled()


def test_influx_writer_enabled_with_mock(monkeypatch):
    """Test that InfluxWriter can be enabled when we mock the dependencies."""
    # Mock the influxdb_client module
    mock_client = MagicMock()
    mock_write_api = MagicMock()
    mock_client.write_api.return_value = mock_write_api

    # Patch the imports in the module where they are used
    with patch("boltiq_telemetry_ingest.influx_writer.writer.InfluxDBClient", return_value=mock_client), \
         patch("boltiq_telemetry_ingest.influx_writer.writer.SYNCHRONOUS", MagicMock()), \
         patch("boltiq_telemetry_ingest.influx_writer.writer._influxdb_available", True):
        
        writer = InfluxWriter(
            url="http://localhost:8086",
            token="my-token",
            org="my-org",
            bucket="my-bucket"
        )
        # The writer should be enabled because we mocked the dependencies and provided config
        assert writer.is_enabled()
        # Check that the client and write_api were set
        assert writer._client == mock_client
        assert writer._write_api == mock_write_api


def test_write_line_protocol_disabled():
    """Test writing when disabled does nothing and returns False."""
    writer = InfluxWriter()  # Disabled by default
    result = writer.write_line_protocol("line")
    assert result is False


def test_write_line_protocols_disabled():
    """Test writing multiple lines when disabled returns 0."""
    writer = InfluxWriter()  # Disabled by default
    result = writer.write_line_protocols(["line1", "line2"])
    assert result == 0


def test_write_line_protocol_enabled_mock(monkeypatch):
    """Test writing a line when enabled (with mock)."""
    mock_write_api = MagicMock()
    
    with patch("boltiq_telemetry_ingest.influx_writer.writer._influxdb_available", True), \
         patch("boltiq_telemetry_ingest.influx_writer.writer.InfluxDBClient") as mock_client_class, \
         patch("boltiq_telemetry_ingest.influx_writer.writer.SYNCHRONOUS", MagicMock()):
        
        mock_client_instance = MagicMock()
        mock_client_instance.write_api.return_value = mock_write_api
        mock_client_class.return_value = mock_client_instance
        
        writer = InfluxWriter(
            url="http://localhost:8086",
            token="my-token",
            org="my-org",
            bucket="my-bucket"
        )
        # Override the write_api with our mock (since the constructor sets it)
        writer._write_api = mock_write_api
        
        result = writer.write_line_protocol("measurement,tag=value field=1 1234567890")
        assert result is True
        mock_write_api.write.assert_called_once_with(bucket="my-bucket", record="measurement,tag=value field=1 1234567890")


def test_write_line_protocols_enabled_mock(monkeypatch):
    """Test writing multiple lines when enabled (with mock)."""
    mock_write_api = MagicMock()
    
    with patch("boltiq_telemetry_ingest.influx_writer.writer._influxdb_available", True), \
         patch("boltiq_telemetry_ingest.influx_writer.writer.InfluxDBClient") as mock_client_class, \
         patch("boltiq_telemetry_ingest.influx_writer.writer.SYNCHRONOUS", MagicMock()):
        
        mock_client_instance = MagicMock()
        mock_client_instance.write_api.return_value = mock_write_api
        mock_client_class.return_value = mock_client_instance
        
        writer = InfluxWriter(
            url="http://localhost:8086",
            token="my-token",
            org="my-org",
            bucket="my-bucket"
        )
        writer._write_api = mock_write_api
        
        lines = ["line1", "line2", "line3"]
        result = writer.write_line_protocols(lines)
        assert result == 3
        assert mock_write_api.write.call_count == 3


def test_close(monkeypatch):
    """Test closing the client."""
    mock_client = MagicMock()
    
    with patch("boltiq_telemetry_ingest.influx_writer.writer._influxdb_available", True), \
         patch("boltiq_telemetry_ingest.influx_writer.writer.InfluxDBClient", return_value=mock_client), \
         patch("boltiq_telemetry_ingest.influx_writer.writer.SYNCHRONOUS", MagicMock()):
        
        writer = InfluxWriter(
            url="http://localhost:8086",
            token="my-token",
            org="my-org",
            bucket="my-bucket"
        )
        writer.close()
        mock_client.close.assert_called_once()
