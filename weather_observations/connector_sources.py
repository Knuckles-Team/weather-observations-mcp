"""Declared data sources: typed data the SDK reads with `load_declaration`.

The NHC streams map onto the medulla geospatial-v1 vocabulary: each current
storm becomes one :CycloneAdvisoryEvent and each advisory forecast point one
:Prediction (MEDULLA-GEOSPATIAL-R001) through the `ontology_class` hints,
never by re-declaring a class here. The declared fields carry the datatype
properties (eventMagnitude from the storm's knots winds, predictedFor from
the forecast's valid time); the storm's reported position materializes at
certification time from the source's position fields — an edge, never a
field, per the mapping contract's rule 4. Weather observations at a point
stay outside the geospatial rollup: the Open-Meteo point tool is a plain
read with no source declaration here (the environment-v1 vocabulary owns
point weather; the geospatial live-feed contract admits no parallel weather
vocabulary). Bounded sweeps and durable receipts are the SDK source
lifecycle; the retention window is a governed engine fact. See
CONN-WEATHER-OBSERVATIONS-MCP-R002 and the binding contracts: medulla
specs/geospatial-world-model/contracts/connector-geospatial-mapping.md and
scion-sdk specs/scion-source-ingest/contracts/geospatial-live-feed.md.
"""

from scion_sdk.ingest.live_declaration import source_meta

SCHEMA_VERSION = 1

SOURCES = (
    source_meta(
        tool="weather_observations_get_current_storms",
        source_id="weather_nhc_storms",
        record_type="CycloneAdvisoryEvent",
        records_path="activeStorms",
        id_field="id",
        title_field="name",
        ontology_class="CycloneAdvisoryEvent",
        fields={"eventMagnitude": "intensity"},
    ),
    source_meta(
        tool="weather_observations_get_advisory_forecasts",
        source_id="weather_nhc_forecasts",
        record_type="Prediction",
        records_path="forecasts",
        id_field="forecast_id",
        title_field="title",
        ontology_class="Prediction",
        fields={"predictedFor": "forecast_valid_time"},
    ),
)
