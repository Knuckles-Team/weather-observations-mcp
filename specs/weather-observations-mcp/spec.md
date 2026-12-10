# CONN-WEATHER-OBSERVATIONS-MCP — Weather Observations connector

Owner: weather-observations-mcp.

## Outcome

The weather connector serves the NOAA National Hurricane Center feed surface
over MCP: one read tool per public feed operation, and two declared ingest
sources that map each current storm onto the medulla geospatial-v1
`:CycloneAdvisoryEvent` class and each advisory forecast point onto
`:Prediction` — so live cyclone advisories and forecast positions enter the
world model through one vocabulary, with the source's licence and provenance
on the evidence spine, and with no person as a subject anywhere in the
catalog. Raw point weather (the Open-Meteo tool) stays outside the geospatial
rollup: weather observations keep their single declaring module
(environment-v1), and the geospatial rollup covers advisories and forecast
positions only.

## Caller chain

A caller reads the feeds through the served tools
`weather_observations_get_current_storms`,
`weather_observations_get_advisory_forecasts` and
`weather_observations_get_point_observation`
(`weather_observations_mcp/api_client.py`); the SDK serves one tool per `Api`
method and the declared sources (`weather_observations_mcp/connector_sources.py`)
through `connector://resources`. Ingestion rides the SDK source lifecycle
(SCION-SOURCE-INGEST-R001: bounded extract, durable receipts, checkpoint
advance); the retention window is a governed engine fact (MEDULLA-GEOSPATIAL-
R005) — the connector holds no retention code of its own.

## Cross-repo seams

- Binds the medulla contract `specs/geospatial-world-model/contracts/connector-geospatial-mapping.md`
  (MEDULLA-GEOSPATIAL-R001 vocabulary, MEDULLA-GEOSPATIAL-R002 shapes): the
  streams map onto `:CycloneAdvisoryEvent` and `:Prediction`; they never
  redeclare a domain class.
- Binds the scion-sdk contract `specs/scion-source-ingest/contracts/geospatial-live-feed.md`
  (SCION-SOURCE-INGEST-R018): the source declarations and the `ontology_class`
  hints follow the geospatial live-feed family convention; this connector declares no hint
  outside the geospatial-v1 classes.

## Scope

In scope: the feed operations, the source mappings, the prompts, skills and
ontology bookkeeping of the weather surface.
Out of scope: server start, tests of SDK behavior, version files, container
rendering and gates (the SDK and pipelines own them); the geospatial
vocabulary itself (medulla); retention enforcement (the engine); the
environment-v1 weather observations vocabulary (owned by its declaring
module — this connector declares no parallel weather).

## Why a new spec

No spec in this repository owns the weather operations, and no connector spec
owns the NOAA/NHC feed surface. The geospatial vocabulary this connector maps
onto is owned by medulla (MEDULLA-GEOSPATIAL); the adapter family convention
is owned by scion-sdk (SCION-SOURCE-INGEST-R018). This spec owns this
connector's behavior against those contracts.

## User Scenarios & Testing

### User Story 1 - Read cyclone feeds (Priority: P1)

An operator reads the current storms, the advisory forecast points for one storm or basin, and the point weather at a coordinate.

**Acceptance Scenarios**:

1. **Given** the feed is reachable, **When** the operator reads the current storms, **Then** the reply is the NHC current-storms document.
2. **Given** a storm id or a basin name, **When** the operator reads advisory forecasts, **Then** the reply carries flat forecast records under `forecasts`.
3. **Given** a latitude and longitude in range, **When** the operator reads the point observation, **Then** the reply carries the current weather block.

### User Story 2 - Ingest advisories into the world model (Priority: P1)

The SDK source lifecycle loads two declared sources, so storms and forecast points enter the graph as geospatial classes.

**Acceptance Scenarios**:

1. **Given** the source declarations, **When** the SDK loads them, **Then** storms map onto `CycloneAdvisoryEvent` and forecast points onto `Prediction`.
2. **Given** the connector ontology, **When** the SDK reads it, **Then** it declares sync bookkeeping and no domain class.

### User Story 3 - Events, never people (Priority: P2)

A steward checks that no stream or field names a person.

**Acceptance Scenarios**:

1. **Given** the declared sources and locations, **When** the steward inspects them, **Then** none maps onto a person class.

### Edge Cases

- A storm-or-basin argument outside the NHC character set refuses before any request is made; the contract names it `UNKNOWN_BASIN_OR_STORM`.
- A latitude outside -90..90 or a longitude outside -180..180 refuses before any request is made; the contract names it `OUT_OF_RANGE_COORDINATES`.
- A forecast point with a missing forecast hour keeps the storm name as its title.
- A forecast feature with no geometry yields null latitude and longitude, never a fabricated position.

## Requirements

- **FR-001**: The connector serves the three read tools with the character-set guard and the range checks. Rows: `CONN-WEATHER-OBSERVATIONS-MCP-R001`.
- **FR-002**: The two declared sources map onto the geospatial classes. Rows: `CONN-WEATHER-OBSERVATIONS-MCP-R002`.
- **FR-003**: The ontology declares sync bookkeeping only. Rows: `CONN-WEATHER-OBSERVATIONS-MCP-R003`.
- **FR-004**: The catalog models events, never people. Rows: `CONN-WEATHER-OBSERVATIONS-MCP-R004`.

## Success Criteria

- **SC-001**: Every argument outside its guard refuses before any outbound request. Rows: `CONN-WEATHER-OBSERVATIONS-MCP-R001`.
- **SC-002**: Both declared sources load with a geospatial-v1 class and no redeclared class. Rows: `CONN-WEATHER-OBSERVATIONS-MCP-R002`, `CONN-WEATHER-OBSERVATIONS-MCP-R003`.
- **SC-003**: No declared stream or field names a person. Rows: `CONN-WEATHER-OBSERVATIONS-MCP-R004`.

## Assumptions

- The NHC and Open-Meteo documents stay public and keyless.
- The SDK owns transport, retries and the source lifecycle.
- Medulla owns the geospatial vocabulary and the retention window.
