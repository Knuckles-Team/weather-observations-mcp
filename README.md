# weather-observations-mcp

![PyPI - Version](https://img.shields.io/pypi/v/weather-observations-mcp)
![PyPI - License](https://img.shields.io/pypi/l/weather-observations-mcp)
![GitHub last commit](https://img.shields.io/github/last-commit/Knuckles-Team/weather-observations-mcp)

> MCP connector for the NOAA/NHC weather feeds.

## Overview

The SDK serves everything over MCP: tools, prompts, skills, ontology resources and the data-source declaration (`connector://resources`).

Each current storm becomes one `CycloneAdvisoryEvent` fact and each advisory
forecast point one `Prediction` fact of the medulla geospatial-v1 vocabulary
through the declared source mappings — the connector never redeclares a
domain class, models cyclones only (never people), and leaves bounded sweeps,
durable receipts and the retention window to the SDK and the engine. Raw point
weather stays outside the geospatial rollup: the Open-Meteo point tool is a
plain read with no source declaration. See `specs/weather-observations-mcp/`.

## Tools

The SDK serves one tool per `Api` method of `weather_observations_mcp/api_client.py`, named `<prefix>_<method>`. Every tool is read-only.

| Tool | What it does |
|---|---|
| `weather_observations_get_advisory_forecasts` | GET the NHC tropical weather summary map service: advisory forecast points. |
| `weather_observations_get_current_storms` | GET /CurrentStorms.json: read the NHC current-storms document. |
| `weather_observations_get_point_observation` | GET https://api.open-meteo.com/v1/forecast: current point weather. |

## Data sources

Declared in `weather_observations_mcp/connector_sources.py` and served as `connector://resources`.

| Source | Tool | Record type |
|---|---|---|
| `weather_nhc_storms` | `weather_observations_get_current_storms` | `CycloneAdvisoryEvent` |
| `weather_nhc_forecasts` | `weather_observations_get_advisory_forecasts` | `Prediction` |

## Installation

```bash
pip install weather-observations-mcp
weather-observations-mcp --transport stdio
```

For HTTP, `weather-observations-mcp --transport streamable-http --host 0.0.0.0 --port 8000`. The connector is also published as a container image by the shared release pipeline.

## Configuration

| Variable | Kind |
|---|---|
| `WEATHER_OBSERVATIONS_BASE_URL` | Endpoint |

`WEATHER_OBSERVATIONS_BASE_URL` — the NOAA/NHC feed base (e.g.
`https://www.nhc.noaa.gov`). The feeds are public documents: no token is
required. The advisory-forecast map service and the Open-Meteo point service
are absolute-URL reads on their own hosts.

Transport, auth, TLS profile, retries and credential rotation are SDK components; see the scion-sdk documentation for the inherited `SCION_*` and `MCP_*` variables.

## Specifications

Every behavior is a row in `specs/weather-observations-mcp/` with a bound test (`specs/README.md` indexes the specs). Status is computed, never written.

## Development

```bash
uv sync --all-extras
uv run pytest
pre-commit run --all-files
```

`AGENTS.md` holds the contributor guidance, the spec-driven flow and the release steps (bump first, tag last).

## License

MIT. See `LICENSE`.
