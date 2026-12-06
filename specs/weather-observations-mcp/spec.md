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
(`weather_observations/api_client.py`); the SDK serves one tool per `Api`
method and the declared sources (`weather_observations/connector_sources.py`)
through `connector://resources`. Ingestion rides the SDK source lifecycle
(SCION-SOURCE-INGEST-R001: bounded extract, durable receipts, checkpoint
advance); the retention window is a governed engine fact (MEDULLA-GEOSPATIAL-
R005) — the connector holds no retention code of its own.

## Cross-repo seams

- Binds the medulla contract `specs/geospatial-world-model/contracts/connector-geospatial-mapping.md`
  (MEDULLA-GEOSPATIAL-R001 vocabulary, MEDULLA-GEOSPATIAL-R002 shapes): the
  streams map onto `:CycloneAdvisoryEvent` and `:Prediction`; they never
  re-declare a domain class.
- Binds the scion-sdk contract `specs/scion-source-ingest/contracts/geospatial-live-feed.md`
  (SCION-SOURCE-INGEST-R018): the source declarations and the `ontology_class`
  hints follow the geospatial live-feed family convention; the resolver accepts
  only the twenty geospatial-v1 classes and this connector declares no hint
  outside them.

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
