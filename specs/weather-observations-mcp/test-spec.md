# CONN-WEATHER-OBSERVATIONS-MCP — Test specification

| Test ID | Requirement | Proving test |
|---|---|---|
| T-001 | `CONN-WEATHER-OBSERVATIONS-MCP-R001` | `tests/test_api_client.py::test_current_storms_reads_its_document` |
| T-002 | `CONN-WEATHER-OBSERVATIONS-MCP-R001` | `tests/test_api_client.py::test_advisory_forecasts_query_the_map_service` |
| T-003 | `CONN-WEATHER-OBSERVATIONS-MCP-R001` | `tests/test_api_client.py::test_advisory_forecasts_normalize_their_records` |
| T-004 | `CONN-WEATHER-OBSERVATIONS-MCP-R001` | `tests/test_api_client.py::test_an_argument_outside_the_nhc_character_set_refuses` |
| T-005 | `CONN-WEATHER-OBSERVATIONS-MCP-R001` | `tests/test_api_client.py::test_basin_names_widen_to_their_prefix` |
| T-006 | `CONN-WEATHER-OBSERVATIONS-MCP-R001` | `tests/test_api_client.py::test_point_observation_reads_the_open_meteo_service` |
| T-007 | `CONN-WEATHER-OBSERVATIONS-MCP-R001` | `tests/test_api_client.py::test_coordinates_outside_their_ranges_refuse` |
| T-008 | `CONN-WEATHER-OBSERVATIONS-MCP-R002` | `tests/test_api_client.py::test_the_declared_sources_map_onto_the_geospatial_classes` |
| T-009 | `CONN-WEATHER-OBSERVATIONS-MCP-R003` | `tests/test_api_client.py::test_the_ontology_declares_only_sync_bookkeeping` |
| T-010 | `CONN-WEATHER-OBSERVATIONS-MCP-R004` | `tests/test_api_client.py::test_the_connector_never_tracks_a_person` |

SDK-generated behavior tests (fleet name, content, ontology, source, startup,
version) run from the SDK pytest plugin in any environment that installs it;
this repository copies none of them.
