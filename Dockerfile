FROM python:3.13-slim AS test
WORKDIR /app
COPY requirements.txt requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements-dev.txt
COPY boltiq_telemetry_ingest/ ./boltiq_telemetry_ingest/
COPY tests/ ./tests/
RUN python -m pytest -q && touch /tests-passed

FROM python:3.13-slim
WORKDIR /app
# Copying this file makes the image build fail when the tests fail.
COPY --from=test /tests-passed /tests-passed
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY boltiq_telemetry_ingest/ ./boltiq_telemetry_ingest/
RUN useradd --system appuser
USER appuser
ENTRYPOINT ["python", "-m", "boltiq_telemetry_ingest.cli"]
CMD ["--help"]
