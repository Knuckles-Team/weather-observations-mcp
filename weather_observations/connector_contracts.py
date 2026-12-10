"""What the weather surface declares: tool use, links, data locations and roles.

The SDK serves these as the `ontology://` contracts resource and answers "how
do I do task X" from them. Every tool is called by a step and named by a link.
The locations hold the medulla geospatial-v1 classes the streams map onto
(:CycloneAdvisoryEvent for the storms, :Prediction for the advisory forecast
positions; MEDULLA-GEOSPATIAL-R001); the connector's own ontology declares
only its sync-lifecycle bookkeeping (CONN-WEATHER-OBSERVATIONS-MCP-R003). The
Open-Meteo point tool is a plain read outside the geospatial rollup: point
weather stays environment-v1, so it holds no declared location here.
"""

from scion_sdk.surface_contracts import (
    BusinessRole,
    DataLocation,
    Refusal,
    SurfaceLink,
    ToolStep,
    ToolUseContract,
)

CONTRACTS = (
    ToolUseContract(
        "read-nhc-weather",
        (
            ToolStep(
                "weather_observations_get_current_storms",
                params=(),
                result=("activeStorms",),
            ),
            ToolStep(
                "weather_observations_get_advisory_forecasts",
                params=("basin_or_id",),
                result=("forecasts",),
                refusals=(
                    Refusal(
                        "UNKNOWN_BASIN_OR_STORM",
                        "the argument is neither an NHC storm id (al/ep/cp plus six "
                        "digits) nor a basin name (atlc, epac, cpac)",
                    ),
                ),
            ),
            ToolStep(
                "weather_observations_get_point_observation",
                params=("latitude", "longitude"),
                result=("current",),
                refusals=(
                    Refusal(
                        "OUT_OF_RANGE_COORDINATES",
                        "latitude or longitude is outside its valid range",
                    ),
                ),
            ),
        ),
    ),
)
LINKS = (
    SurfaceLink(
        "read-nhc-weather",
        tools=(
            "weather_observations_get_current_storms",
            "weather_observations_get_advisory_forecasts",
            "weather_observations_get_point_observation",
        ),
        prompts=("weather-observations-operator", "weather-observations-steward"),
        skills=("weather-observations-operations",),
    ),
)
LOCATIONS = (
    DataLocation(
        "weather_nhc_storms",
        ("CycloneAdvisoryEvent",),
        "WEATHER_OBSERVATIONS_BASE_URL",
        "weather_observations_get_current_storms",
        federation_key="id",
    ),
    DataLocation(
        "weather_nhc_forecasts",
        ("Prediction",),
        "WEATHER_OBSERVATIONS_BASE_URL",
        "weather_observations_get_advisory_forecasts",
        federation_key="forecast_id",
    ),
)
ROLES = (BusinessRole("steward", tasks=("read-nhc-weather",)),)
