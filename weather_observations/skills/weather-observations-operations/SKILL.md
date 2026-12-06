---
name: weather-observations-operations
skill_type: skill
domain: connector
description: >-
  Read the NOAA/NHC cyclone feeds and point weather through the connector's
  MCP tools. Use when answering questions about active storms, advisory
  forecast positions or current point conditions.
---

# Weather Observations operations

1. Read the current storms with `weather_observations_get_current_storms`.
2. Read advisory forecast positions with `weather_observations_get_advisory_forecasts`,
   naming one storm id (for example `al052026`) or one basin (`atlc`, `epac`,
   `cpac`); an argument outside those character sets refuses.
3. Read current point weather with `weather_observations_get_point_observation`
   for a latitude/longitude pair; it is a plain read outside the geospatial
   rollup — point weather is not an advisory and declares no source.
4. Report storms and forecast positions with their ids, values and the feed's
   time basis. Never invent a storm, an advisory or a forecast position the
   feeds do not report.
5. The feeds model cyclones, never people: no answer names a natural person
   as a subject of the data.
