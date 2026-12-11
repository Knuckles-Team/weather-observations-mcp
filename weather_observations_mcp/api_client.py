"""The NOAA/NHC weather operations. The SDK serves one MCP tool per public method.

NOAA's National Hurricane Center serves two public weather documents:

- ``https://www.nhc.noaa.gov/CurrentStorms.json`` — the current-storms status
  document; its host is what ``WEATHER_OBSERVATIONS_BASE_URL`` names, so the
  read is a relative path on the SDK-governed client;
- the NHC tropical weather summary map service
  (``mapservices.weather.noaa.gov``) — the advisory forecast points behind the
  current storms, queried with an ABSOLUTE URL because the host is not the
  base URL (httpx uses an absolute URL as-is even when a base URL is set).

The Open-Meteo point-observation service (``api.open-meteo.com``) is served as
a plain read tool with NO source declaration: raw point weather stays in the
environment-v1 vocabulary and out of the geospatial rollup — this connector's
geospatial streams are the advisories and the forecast positions only (the
binding geospatial-live-feed contract admits no parallel weather vocabulary).

Read-only throughout: every feed is a public document, there is no write
path. The current storms become :CycloneAdvisoryEvent facts and each advisory
forecast point one :Prediction fact of the medulla geospatial-v1 vocabulary
through :mod:`weather_observations_mcp.connector_sources`; the connector never
redeclares a domain class (CONN-WEATHER-OBSERVATIONS-MCP-R002/R003).
"""

from __future__ import annotations

import re
from typing import Any

from scion_sdk.exceptions import RefusalError

# An NHC storm id: the basin letters al/ep/cp plus the six-digit season and
# sequence (al052026). The storm-or-basin argument is the query-injection
# guard: only these two character sets reach the ArcGIS `where` clause, and
# each becomes a fully quoted LIKE pattern.
_STORM_ID = re.compile(r"(?:al|ep|cp)\d{6}")
#: The NHC basin names, widened to their storm-id prefixes.
_BASIN_PREFIX = {"atlc": "al", "epac": "ep", "cpac": "cp"}

#: The NHC tropical weather summary map service, layer 5 (advisory forecast
#: points). Queried by absolute URL: its host is not the base URL.
FORECAST_QUERY_URL = (
    "https://mapservices.weather.noaa.gov/tropical/rest/services/tropical/"
    "NHC_tropical_weather_summary/MapServer/5/query"
)
#: The Open-Meteo forecast endpoint (absolute URL, its own host).
POINT_OBSERVATION_URL = "https://api.open-meteo.com/v1/forecast"
#: The point-observation variables read from Open-Meteo's `current` block.
POINT_CURRENT_FIELDS = (
    "temperature_2m,apparent_temperature,precipitation,weather_code,"
    "cloud_cover,wind_speed_10m,wind_direction_10m,visibility"
)


def _forecast_where(basin_or_id: str) -> str:
    """The guarded ArcGIS `where` clause for a storm id or a basin name."""
    if _STORM_ID.fullmatch(basin_or_id):
        return f"idp_source LIKE '{basin_or_id}-%'"
    prefix = _BASIN_PREFIX.get(basin_or_id)
    if prefix is not None:
        return f"idp_source LIKE '{prefix}%'"
    raise RefusalError(
        "UNKNOWN_BASIN_OR_STORM",
        f"{basin_or_id!r} is neither an NHC storm id (al/ep/cp plus six "
        "digits) nor a basin name (atlc, epac, cpac)",
    )


def _forecast_record(feature: dict[str, Any]) -> dict[str, Any]:
    """One advisory forecast point as a flat record, normalized in the Api.

    The family pattern normalizes before declaring: the served record carries
    the declared field names (forecast_id, title, forecast_valid_time, ...)
    so the source declaration maps source fields onto geospatial properties
    without the SDK parsing ArcGIS GeoJSON.
    """
    properties = feature.get("properties") or {}
    coordinates = (feature.get("geometry") or {}).get("coordinates") or []
    storm_name = str(properties.get("stormname") or "").strip()
    try:
        forecast_hours: int | None = int(str(properties.get("tau")).strip())
    except (TypeError, ValueError):
        forecast_hours = None
    title = (
        f"{storm_name} +{forecast_hours:g} h"
        if forecast_hours is not None
        else storm_name
    )
    return {
        "forecast_id": properties.get("idp_source"),
        "title": title,
        "storm_name": storm_name,
        "forecast_hours": forecast_hours,
        "forecast_valid_time": properties.get("validtime"),
        "advisory_number": properties.get("advisnum"),
        "max_wind_knots": properties.get("maxwind"),
        "gust_knots": properties.get("gust"),
        "latitude": coordinates[1] if len(coordinates) > 1 else None,
        "longitude": coordinates[0] if coordinates else None,
    }


class Api:
    """One method per NOAA/NHC weather operation."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def get_current_storms(self) -> dict[str, Any]:
        """GET /CurrentStorms.json: read the NHC current-storms document.

        Read-only: the catalog is a public document. Each active storm is one
        :CycloneAdvisoryEvent through the declared source mapping.
        """
        return self._http.get("/CurrentStorms.json").json()

    def get_advisory_forecasts(self, basin_or_id: str) -> dict[str, Any]:
        """GET the NHC tropical weather summary map service: advisory forecast points.

        `basin_or_id` names one NHC storm (for example `al052026`) or one
        basin (`atlc`, `epac`, `cpac`); anything else refuses with a typed
        reason — the query-injection guard. The forecast points are returned
        normalized under `forecasts`, one flat record per point. Read-only:
        the service is a public document.
        """
        params = {
            "where": _forecast_where(basin_or_id),
            "outFields": "idp_source,stormname,advisnum,tau,validtime,maxwind,gust",
            "outSR": 4326,
            "resultRecordCount": 500,
            "geometryPrecision": 4,
            "f": "geojson",
        }
        payload = self._http.get(FORECAST_QUERY_URL, params=params).json()
        return {"forecasts": [_forecast_record(f) for f in payload.get("features", [])]}

    def get_point_observation(
        self, latitude: float, longitude: float
    ) -> dict[str, Any]:
        """GET https://api.open-meteo.com/v1/forecast: current point weather.

        A plain read with no source declaration: point weather stays in the
        environment-v1 vocabulary, outside this connector's geospatial
        rollup. Coordinates are range-checked; anything outside refuses.
        """
        if not -90.0 <= latitude <= 90.0:
            raise RefusalError(
                "OUT_OF_RANGE_COORDINATES", f"latitude {latitude} is outside -90..90"
            )
        if not -180.0 <= longitude <= 180.0:
            raise RefusalError(
                "OUT_OF_RANGE_COORDINATES",
                f"longitude {longitude} is outside -180..180",
            )
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": POINT_CURRENT_FIELDS,
            "timezone": "auto",
        }
        return self._http.get(POINT_OBSERVATION_URL, params=params).json()
