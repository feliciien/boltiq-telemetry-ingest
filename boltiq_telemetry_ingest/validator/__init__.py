"""Validator module for telemetry ingest."""

from .trade_validator import validate_trade, ValidationResult

__all__ = ["validate_trade", "ValidationResult"]
