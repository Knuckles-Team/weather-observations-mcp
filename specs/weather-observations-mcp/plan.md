# CONN-WEATHER-OBSERVATIONS-MCP — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).
Component: Connector
Code: ../../weather_observations_mcp/api_client.py ../../weather_observations_mcp/connector_sources.py ../../tests/test_api_client.py

## Summary

The connector serves three read-only NOAA and Open-Meteo tools and declares two ingest sources that map storms and forecast points onto geospatial-v1 classes. A fleet agent reaches it through arbora. The runtime owner is `scion-sdk`, whose client factory and source lifecycle this package reuses.

## Technical Context

- **Language/Version**: Python 3.12–3.14
- **Primary Dependencies**: `scion-sdk`
- **Storage**: N/A; the connector keeps no state
- **Testing**: pytest with a mocked HTTP client; the SDK plugin covers SDK behavior
- **Target Platform**: Linux containers built by the fleet pipeline
- **Project Type**: connector (MCP server)
- **Performance Goals**: one request per tool call; the forecast query caps at 500 records
- **Constraints**: read-only; no credential; no network in tests
- **Scale/Scope**: three tools, two sources

## Constitution Check

- One owner per concept: pass. The connector owns calls and mappings; medulla owns the vocabulary.
- Connectors depend on the SDK only: pass.
- No ratchets: pass. The rows add no suppression.

## Project Structure

```text
weather_observations_mcp/api_client.py         existing  Api, guards, forecast normalization
weather_observations_mcp/auth.py               existing  client from SDK components
weather_observations_mcp/connector_contracts.py existing tool-use contract and refusals
weather_observations_mcp/connector_sources.py  existing  declared ingest sources
weather_observations_mcp/ontology/             existing  bookkeeping ontology
weather_observations_mcp/prompts/              existing  operator and steward prompts
weather_observations_mcp/skills/               existing  packaged skills
tests/test_api_client.py                   existing  offline tests
```

## Phase 0: Research

No unknowns remain. [research.md](research.md) grounds each touched file and cross-repo row.

## Phase 1: Design

- **Owner:** weather-observations-mcp owns every row; scion-sdk owns the runtime.
- **Cohesion:** one `Api` class; pure helpers build the query and the flat records.
- **Dependency direction:** the package depends on scion-sdk only.
- **Interface depth:** None. The SDK serves one tool per `Api` method.
- **Special cases:** guard refusals happen before any request.
- **State:** none.
- **Environment:** Python 3.12–3.14; tests mock the HTTP client.

## Phase 2: Task approach

`tasks.md` holds one task line per row, producer first: the Api, then the sources, then the ontology and the ethics check.

## Complexity Tracking

None. The constitution check passed.

## Build contract

The repository pre-commit hooks apply. The offline suite (`pytest -q`) needs no network, and each row has a bound test that exists and runs.

## Production caller chain

1. A fleet agent reaches the server through arbora over MCP.
2. The SDK serves each `Api` method as a tool from `weather_observations_mcp/api_client.py`.
3. The tool reads the public document through the client built in `weather_observations_mcp/auth.py`.
4. The SDK loads `weather_observations_mcp/connector_sources.py::SOURCES` for ingest.

## Cross-repo seams

- medulla geospatial mapping contract: `MEDULLA-GEOSPATIAL-R001`, `MEDULLA-GEOSPATIAL-R002`.
- scion-sdk live-feed family convention: `SCION-SOURCE-INGEST-R018`.


## Architecture (detail)

`weather_observations_mcp/api_client.py` holds one method per NOAA/NHC feed
operation with the storm-or-basin character-set guard, the coordinate
range-checks, and the forecast-point normalization (flat records built in
the Api before declaring). `weather_observations_mcp/auth.py` builds the client
from SDK components (`NoAuth` — the feeds are public documents). The SDK
`Connector` and `run` entry serve one tool per method, the prompts, skills,
ontology resources and the source declarations.

## Interfaces

Entry point `scion_sdk.connector`: `weather-observations-mcp = "weather_observations_mcp:connector"`.
Settings: `WEATHER_OBSERVATIONS_BASE_URL`. Tools:
`weather_observations_get_current_storms`,
`weather_observations_get_advisory_forecasts`,
`weather_observations_get_point_observation`. Sources:
`weather_nhc_storms` → `CycloneAdvisoryEvent` and `weather_nhc_forecasts` →
`Prediction` (geospatial-v1).

## Reuse

Auth, TLS, delegation and retries: `scion_sdk.auth.client_factory`. Paging and
bounded extract: the SDK source lifecycle. The geospatial vocabulary and its
shapes: medulla geospatial-v1 (MEDULLA-GEOSPATIAL-R001/R002). The adapter
family convention: scion-sdk SCION-SOURCE-INGEST-R018/R018.1.

## Decisions

- One read tool per feed operation, not one tool per storm or basin: the
  storm-or-basin argument is a parameter of the map-service query (never a
  dispatch tool).
- Forecast points are normalized in the Api (the family pattern normalizes
  before declaring): the served records carry the declared field names, so
  the source declaration maps source fields onto geospatial properties
  without the SDK parsing ArcGIS GeoJSON.
- Absolute URLs are used as-is when a base URL is set (httpx): the map
  service and the Open-Meteo service are documented as absolute-URL reads
  in the Api docstrings.
- The Open-Meteo point tool is a plain read with no source declaration:
  weather observations keep their single declaring module (environment-v1);
  the geospatial rollup covers advisories and forecast positions only.
- Bookkeeping-only ontology: the connector declares `WeatherObservationsSyncRun`,
  never a second copy of the domain classes (the medulla mapping contract).
- No retention code: the window fact is governed engine-side (R005).
- Public documents need no token: `NoAuth`, no secret in source or config.
- Naming deviation, resolved: the scaffold ran the service-track name
  `weather-observations` for the onboarding, service and image assets while
  the repository and package track is `weather-observations-mcp` (the
  pyproject pip name, console script and entry point). The fleet-facing
  identity is now aligned to `weather-observations-mcp` on the sibling
  convention (`<repo>-mcp`): the image installs and runs the published
  distribution, the onboarding repository URL names the real repository
  (the non-mcp repository does not exist), and the arbora connector/server
  entry plus the Kubernetes server identity (service, ingress, cluster DNS,
  allowed hosts, probe host, image and secret-store key) carry the aligned
  name. The in-repo directory track names and internal asset names
  (prompt, skill and ontology file names, the spec area directory) keep the
  scaffolded service track — they are paths and internal labels, not
  fleet-facing identity. Deployment prerequisite: the secret store holds
  the key `weather-observations-mcp` before the first apply.
