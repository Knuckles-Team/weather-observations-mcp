# CONN-WEATHER-OBSERVATIONS-MCP quickstart

Run the proof from a fresh checkout after `uv sync --locked --extra test`:

- `uv run pytest tests/test_api_client.py -q` — the offline row tests
- `uv run pytest tests/test_api_client.py::test_advisory_forecasts_normalize_their_records -q` — the forecast scenario

The served scenario reads each tool through a mocked HTTP client. The ingest scenario loads the declared sources and checks their geospatial classes.
