# CONN-WEATHER-OBSERVATIONS-MCP — Tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. One task per row; the Api comes first.

- [x] T001 [US1] CONN-WEATHER-OBSERVATIONS-MCP-R001 Three feed tools with the character-set guard and range checks.
- [x] T002 [US2] CONN-WEATHER-OBSERVATIONS-MCP-R002 Declared sources map onto the geospatial classes.
- [x] T003 [US2] CONN-WEATHER-OBSERVATIONS-MCP-R003 Ontology declares lifecycle bookkeeping only.
- [x] T004 [US3] CONN-WEATHER-OBSERVATIONS-MCP-R004 Ethics boundary: cyclones, never people.
- [x] T005 [US1] CONN-WEATHER-OBSERVATIONS-MCP-R005 Serve the scion-sdk 0.16 line: move the pin, relock, and bind the test.
- [ ] T006 [US1] CONN-WEATHER-OBSERVATIONS-MCP-R006 Execute the consolidation merge when the consolidation lane runs it: move the tools and classes to the weather-and-water connector (under the breakwater name), RETIRE every row of this connector with pointers to the the weather-and-water connector (under the breakwater name) rows, re-point consumers in the same change, and add `tests/test_merge_retirement.py::test_connector_is_retired_with_pointers` (planned).
