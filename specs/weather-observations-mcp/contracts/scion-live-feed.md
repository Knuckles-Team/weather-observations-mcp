# Contract — scion-sdk live-feed family convention

Provider: scion-sdk SCION-SOURCE-INGEST-R018
Consumer: weather-observations-mcp CONN-WEATHER-OBSERVATIONS-MCP-R002
Consumer: weather-observations-mcp CONN-WEATHER-OBSERVATIONS-MCP-R003

## Wire shape

Each source declaration comes from the SDK `source_meta` helper with an `ontology_class` hint. The hint is a geospatial-v1 class. The Api normalizes forecast points into flat records before declaring.

## Refusal codes

- `UNKNOWN_BASIN_OR_STORM`: the forecast argument is outside the NHC character set. The Api refuses before any request with a `ValueError`; the contract names the code.
- `OUT_OF_RANGE_COORDINATES`: the point coordinates are out of range. The Api refuses before any request with a `ValueError`; the contract names the code.

## Authoritative types

`weather_observations_mcp/connector_sources.py::SOURCES`.

## Test vectors

`tests/test_api_client.py::test_the_declared_sources_map_onto_the_geospatial_classes` and `tests/test_api_client.py::test_the_ontology_declares_only_sync_bookkeeping`.
