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

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-WEATHER-OBSERVATIONS-MCP-R001` | `CONN-WEATHER-OBSERVATIONS-MCP-R001` (guards refuse before any request) | n/a: the SDK client owns upstream outage handling | n/a: each call is stateless | `CONN-WEATHER-OBSERVATIONS-MCP-R001` (a feature with missing fields yields null values) | n/a: every call is a read | `CONN-WEATHER-OBSERVATIONS-MCP-R001` (the forecast query caps at 500 records) | n/a: public documents, no credential | n/a: the feed URLs are the only coupling |
| `CONN-WEATHER-OBSERVATIONS-MCP-R002` | n/a: declarations are static data | `CONN-WEATHER-OBSERVATIONS-MCP-R001` (the sources name the served tools) | n/a: declarations are immutable | n/a: the SDK lifecycle owns partial sweeps | n/a: the SDK lifecycle owns receipts | n/a: the SDK lifecycle bounds the sweep | n/a: no credential in the declaration | `CONN-WEATHER-OBSERVATIONS-MCP-R002` (a class change fails the declared-source test) |
| `CONN-WEATHER-OBSERVATIONS-MCP-R003` | n/a: the ontology is static data | n/a: the file ships in the package | n/a: the file is immutable | n/a: the file loads whole or not at all | n/a: loading is a read | n/a: no I/O bound | n/a: no credential | n/a: bookkeeping classes only, no stored data to migrate |
| `CONN-WEATHER-OBSERVATIONS-MCP-R004` | n/a: the check reads static declarations | `CONN-WEATHER-OBSERVATIONS-MCP-R002` (the check reads the declared sources) | n/a: the check is a read | n/a: the check is all or nothing | n/a: the check is repeatable | n/a: no I/O bound | `CONN-WEATHER-OBSERVATIONS-MCP-R004` (no person class is reachable) | n/a: no stored data |
| `CONN-WEATHER-OBSERVATIONS-MCP-R005` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: the manifest and the lock resolve whole or not at all | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-WEATHER-OBSERVATIONS-MCP-R005` (the bound test fails when a pin leaves the 0.16 line or the lock resolves another line) |
| `CONN-WEATHER-OBSERVATIONS-MCP-R006` | n/a: the merge change validates the the weather-and-water connector (under the breakwater name) build before any surface moves | n/a: the merge input is the consolidation decision and this connector's committed surface; a missing source refuses the merge before any surface changes | n/a: the merge is a single build-time cutover; no runtime state | `CONN-WEATHER-OBSERVATIONS-MCP-R006` (a partially moved surface is never served; the cutover is all-or-nothing and the suite must stay green) | `CONN-WEATHER-OBSERVATIONS-MCP-R006` (the cutover is deterministic: same inputs, same moved surface) | n/a: no runtime limit; the merge budget is set by the builder, not the served surface | n/a: the tool surface is the boundary; upstream auth moves with the tools | `CONN-WEATHER-OBSERVATIONS-MCP-R006` (a superseding consolidation decision re-points the merge and re-proves the row) |

## Row test entries

- `CONN-WEATHER-OBSERVATIONS-MCP-R005`: `tests/test_scion_0_16.py::test_the_scion_sdk_0_16_line_is_served` — parses pyproject.toml, asserts every scion-sdk requirement holds >=0.16.0,<0.17, reads uv.lock for a resolved 0.16.x scion-sdk, and imports the SDK RefusalError the served refusals ride on.
- `CONN-WEATHER-OBSERVATIONS-MCP-R006`: `tests/test_merge_retirement.py::test_connector_is_retired_with_pointers` (planned; the merge change adds the test): after the merge change, every row of this connector is RETIRED with a pointer to a the weather-and-water connector (under the breakwater name) row, and no consumer references the retired surface.
