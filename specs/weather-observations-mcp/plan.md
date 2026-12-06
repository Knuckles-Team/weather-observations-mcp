# CONN-WEATHER-OBSERVATIONS-MCP — Plan

## Architecture

`weather_observations/api_client.py` holds one method per NOAA/NHC feed
operation with the storm-or-basin character-set guard, the coordinate
range-checks, and the forecast-point normalization (flat records built in
the Api before declaring). `weather_observations/auth.py` builds the client
from SDK components (`NoAuth` — the feeds are public documents). The SDK
`Connector` and `run` entry serve one tool per method, the prompts, skills,
ontology resources and the source declarations.

## Interfaces

Entry point `scion_sdk.connector`: `weather-observations-mcp = "weather_observations:connector"`.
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
