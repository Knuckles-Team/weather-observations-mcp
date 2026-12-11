# CONN-WEATHER-OBSERVATIONS-MCP — Research

Governing spec: [spec.md](spec.md). Plan: [plan.md](plan.md).

## Grounding

- Entry point: `weather_observations_mcp/auth.py:9` builds the client; the SDK serves one tool per `Api` method.
- Caller: `weather_observations_mcp/api_client.py:101` (`Api`) holds the three served read operations.
- Caller: `weather_observations_mcp/api_client.py:67` (`_forecast_record`) normalizes forecast points before declaring.
- Contract: `weather_observations_mcp/connector_contracts.py:22` declares the tool-use contract and its two typed refusals.
- Contract: `weather_observations_mcp/connector_contracts.py:69` declares the data locations for the two sources.
- Data store: none. The connector keeps no state; `weather_observations_mcp/api_client.py:101` reads public documents through the SDK client.
- Data declaration: `weather_observations_mcp/connector_sources.py:25` holds `SOURCES`, the two declared ingest sources.
- Data declaration: `weather_observations_mcp/ontology/weather-observations.ttl` holds the bookkeeping ontology, bound by `CONN-WEATHER-OBSERVATIONS-MCP-R003`.
- SDK error path: `Api` methods run in `scion_sdk/mcp/_method_invoke.py:136` with no exception handling. The middleware at `scion_sdk/mcp/middleware.py:125` keeps three kinds of error as they are (`scion_sdk/mcp/middleware.py:59`). They are an error with an integer `code` and string `reason`, a `PermissionError` and a `ToolError`. A plain `ValueError` or `TypeError` reaches the FastMCP handler (`fastmcp/server/middleware/error_handling.py:105`). The caller then sees JSON-RPC error -32602 `Invalid params` with the exception text. No code under `scion_sdk/mcp/` reads `ToolStep.refusals`. The `Refusal` entries only feed the contracts graph (`scion_sdk/surface_contracts/__init__.py:335`).
- Existing rows: `CONN-WEATHER-OBSERVATIONS-MCP-R001` to `CONN-WEATHER-OBSERVATIONS-MCP-R004` in [requirements.md](requirements.md).
- Cross-repo row: `MEDULLA-GEOSPATIAL-R001` (vocabulary) and `MEDULLA-GEOSPATIAL-R005` (retention window).
- Cross-repo row: `SCION-SOURCE-INGEST-R001` (source lifecycle) and `SCION-SOURCE-INGEST-R018` (live-feed family convention).

## Assumptions

- A-1: The NHC feeds and the point service need no credential. Status: resolved-by-fact `weather_observations_mcp/auth.py:11` (`NoAuth`). Decision: no secret in source or config.
- A-2: A storm-or-basin value outside the NHC character set must not reach the query. Status: resolved-by-fact `weather_observations_mcp/api_client.py:35`. Decision: the contract names the refusal `UNKNOWN_BASIN_OR_STORM`; the call raises a plain `ValueError`, served as -32602 `Invalid params` (D-4).
- A-3: The map service host differs from the base URL. Status: decided D-1. Decision: read it by absolute URL, as the Api docstring states.
- A-4: Point weather stays outside the geospatial rollup. Status: decided D-2. Decision: the Open-Meteo tool has no source declaration.
- A-5: The engine owns retention of advisory facts. Status: resolved-by-fact `MEDULLA-GEOSPATIAL-R005`. Decision: the connector holds no retention code.

## Gap sweep

- crud: CONN-WEATHER-OBSERVATIONS-MCP-R001
- consumers: CONN-WEATHER-OBSERVATIONS-MCP-R002
- config: n/a: the only setting is the base URL variable the SDK client factory reads
- docs: CONN-WEATHER-OBSERVATIONS-MCP-R004
- observability: n/a: the SDK serves tracing and metrics for every tool; the connector adds none
- security-privacy: CONN-WEATHER-OBSERVATIONS-MCP-R004
- performance: CONN-WEATHER-OBSERVATIONS-MCP-R002
- deploy: n/a: the image, chart and onboarding assets belong to the SDK and pipelines
- non-goals: CONN-WEATHER-OBSERVATIONS-MCP-R003

## Contradictions

- same-repo: none found against the rows of this repository
- cross-repo-index: none found; the index is absent locally and the cited MEDULLA and SCION rows are bound by seam
- constitution: none found
- ecosystem-boundaries: none found; the connector owns calls and mappings only, medulla owns the vocabulary
- C-1: The repository and spec directory are `weather-observations-mcp` while the package directory is `weather_observations_mcp/`. Resolution: decided D-3.
- C-2: The contract names `UNKNOWN_BASIN_OR_STORM` and `OUT_OF_RANGE_COORDINATES`, but the Api raises plain `ValueError` and the SDK does not map the codes. Resolution: decided D-4.

## Decisions

- D-1: The map service host differs from the base URL, so the Api reads it by absolute URL.
- D-2: The Open-Meteo tool has no source declaration, because point weather stays outside the geospatial rollup.
- D-3: The package keeps its scaffold directory name; the plan records the naming decision.
- D-4: The contract codes document the refusals. The wire carries -32602 `Invalid params` with the `ValueError` text. Mapping codes onto errors belongs to scion-sdk. (Superseded by CONN-WEATHER-OBSERVATIONS-MCP-R005: SDK 0.16 ships `RefusalError`, so the declared `UNKNOWN_BASIN_OR_STORM` and `OUT_OF_RANGE_COORDINATES` refusals now ride the typed-refusal exception and carry their codes.)
- D-5: The cross-repo rows stay cited as written. The `contract-coverage` gate and the cross-repo index check them once the index is available.

## Alternatives

- One tool per storm or basin. Rejected: the argument is a query parameter, not a dispatch key.
- Declare a source for the point observation. Rejected: point weather belongs to the environment-v1 vocabulary.
- Redeclare the geospatial classes in the connector ontology. Rejected: medulla owns them and the mapping contract forbids copies.
- Parse ArcGIS GeoJSON in the SDK. Rejected: the Api normalizes into flat records so the declaration stays plain field mapping.

## Review

- Author: connector author agent
- Reviewer: independent reviewer agent
- R-1: The contract codes `UNKNOWN_BASIN_OR_STORM` and `OUT_OF_RANGE_COORDINATES` are not mapped onto the raised errors; the contract files said the Api refuses with them. Closed by: decided D-4
- R-2: `plan.md` named `httpx` as a dependency; `pyproject.toml` lists only `scion-sdk`. Closed by: CONN-WEATHER-OBSERVATIONS-MCP-R001
- R-3: `spec.md` and the live-feed contract stated that a resolver accepts twenty classes; the installed scion-sdk has no such module. The text is removed. Closed by: CONN-WEATHER-OBSERVATIONS-MCP-R002
- R-4: The R002 upgrade cell named the ontology test as cover for a class change; the declared-source test covers it. Closed by: CONN-WEATHER-OBSERVATIONS-MCP-R002
- R-5: C-1 claimed a README index once named another spec; nothing shows that. It now states the checked directory difference. Closed by: decided D-3
R-6: The cited cross-repo rows `MEDULLA-GEOSPATIAL-*` and `SCION-SOURCE-INGEST-*` are absent from the local medulla and scion-sdk spec trees, and the installed scion-sdk has no `geospatial` module. Closed by: decided D-5
