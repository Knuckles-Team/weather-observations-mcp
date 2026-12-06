# weather-observations-mcp

MCP connector for the NOAA/NHC weather feeds. The SDK serves everything over MCP:
tools, prompts, skills, ontology resources and the data-source declaration
(`connector://resources`).

    pip install weather-observations-mcp
    weather-observations-mcp --transport stdio

Settings: `WEATHER_OBSERVATIONS_BASE_URL` — the NOAA/NHC feed base (e.g.
`https://www.nhc.noaa.gov`). The feeds are public documents: no token is
required. The advisory-forecast map service and the Open-Meteo point service
are absolute-URL reads on their own hosts.

Each current storm becomes one `CycloneAdvisoryEvent` fact and each advisory
forecast point one `Prediction` fact of the medulla geospatial-v1 vocabulary
through the declared source mappings — the connector never re-declares a
domain class, models cyclones only (never people), and leaves bounded sweeps,
durable receipts and the retention window to the SDK and the engine. Raw point
weather stays outside the geospatial rollup: the Open-Meteo point tool is a
plain read with no source declaration. See `specs/weather-observations-mcp/`.
