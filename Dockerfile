# BoltIQ Telemetry Ingest - Dockerfile
# Multi-stage build for minimal production image

# Build stage
FROM python:3.11-slim AS builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Copy source code
COPY boltiq_telemetry_ingest/ ./boltiq_telemetry_ingest/
COPY tests/ ./tests/

# Run tests in build stage
RUN python -m pytest tests/ -v

# Production stage
FROM python:3.11-slim AS production

WORKDIR /app

# Create non-root user
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Copy installed packages from builder
COPY --from=builder /root/.local /home/appuser/.local

# Copy application code
COPY --from=builder /app/boltiq_telemetry_ingest ./boltiq_telemetry_ingest

# Set ownership
RUN chown -R appuser:appuser /app

USER appuser

# Add local packages to PATH
ENV PATH=/home/appuser/.local/bin:$PATH

# Default command
ENTRYPOINT ["python", "-m", "boltiq_telemetry_ingest.cli"]
CMD ["--help"]
