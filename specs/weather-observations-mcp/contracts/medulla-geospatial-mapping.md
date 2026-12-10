# Contract — medulla geospatial mapping

Provider: medulla MEDULLA-GEOSPATIAL-R001
Consumer: weather-observations-mcp CONN-WEATHER-OBSERVATIONS-MCP-R002
Consumer: weather-observations-mcp CONN-WEATHER-OBSERVATIONS-MCP-R003

## Wire shape

The connector declares two sources. Source `weather_nhc_storms` has `record_type` and `ontology_class` `CycloneAdvisoryEvent`, `records_path` `activeStorms`, `id_field` `id`. Source `weather_nhc_forecasts` has `ontology_class` `Prediction`, `records_path` `forecasts`, `id_field` `forecast_id`. The connector never redeclares a domain class. The storm position materializes as an edge, never a field (MEDULLA-GEOSPATIAL-R002).

## Refusal codes

- `UNKNOWN_BASIN_OR_STORM`: the forecast argument is neither a storm id nor a basin name. No request goes out. The Api raises `ValueError`; the contract names the code.
- `OUT_OF_RANGE_COORDINATES`: a latitude or longitude is outside its range. No request goes out. The Api raises `ValueError`; the contract names the code.

## Authoritative types

`weather_observations_mcp/connector_sources.py::SOURCES` and `weather_observations_mcp/connector_contracts.py::LOCATIONS`.

## Test vectors

`tests/test_api_client.py::test_the_declared_sources_map_onto_the_geospatial_classes`.
