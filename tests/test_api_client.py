"""Tests of the weather client logic and its declarations. SDK behavior is tested by the SDK plugin."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest
from scion_sdk.exceptions import RefusalError

from weather_observations_mcp.api_client import (
    POINT_CURRENT_FIELDS,
    POINT_OBSERVATION_URL,
    Api,
)
from weather_observations_mcp.connector_contracts import LOCATIONS
from weather_observations_mcp.connector_sources import SOURCES

PKG = Path(__file__).resolve().parents[1] / "weather_observations_mcp"

FORECAST_QUERY_URL = (
    "https://mapservices.weather.noaa.gov/tropical/rest/services/tropical/"
    "NHC_tropical_weather_summary/MapServer/5/query"
)


def _source_entries(sources: tuple[dict[str, Any], ...]) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for declaration in sources:
        for value in declaration.values():
            if isinstance(value, list):
                entries.extend(entry for entry in value if isinstance(entry, dict))
    return entries


def _sources_by_id() -> dict[str, dict[str, Any]]:
    return {entry["source_id"]: entry for entry in _source_entries(SOURCES)}


# spec: CONN-WEATHER-OBSERVATIONS-MCP-R001
@pytest.mark.spec("CONN-WEATHER-OBSERVATIONS-MCP-R001")
def test_current_storms_reads_its_document() -> None:
    http = MagicMock()
    api = Api(http)

    api.get_current_storms()

    http.get.assert_called_once_with("/CurrentStorms.json")


# spec: CONN-WEATHER-OBSERVATIONS-MCP-R001
@pytest.mark.spec("CONN-WEATHER-OBSERVATIONS-MCP-R001")
def test_advisory_forecasts_query_the_map_service() -> None:
    http = MagicMock()
    http.get.return_value.json.return_value = {"features": []}
    api = Api(http)

    api.get_advisory_forecasts("al052026")

    http.get.assert_called_once_with(
        FORECAST_QUERY_URL,
        params={
            "where": "idp_source LIKE 'al052026-%'",
            "outFields": "idp_source,stormname,advisnum,tau,validtime,maxwind,gust",
            "outSR": 4326,
            "resultRecordCount": 500,
            "geometryPrecision": 4,
            "f": "geojson",
        },
    )


# spec: CONN-WEATHER-OBSERVATIONS-MCP-R001
@pytest.mark.spec("CONN-WEATHER-OBSERVATIONS-MCP-R001")
def test_advisory_forecasts_normalize_their_records() -> None:
    http = MagicMock()
    http.get.return_value.json.return_value = {
        "features": [
            {
                "geometry": {"coordinates": [-75.5, 25.25]},
                "properties": {
                    "idp_source": "al052026-003_5day_pts",
                    "stormname": "SARAH",
                    "advisnum": 3,
                    "tau": "012",
                    "validtime": "2026120612",
                    "maxwind": 75,
                    "gust": 90,
                },
            }
        ]
    }
    api = Api(http)

    result = api.get_advisory_forecasts("al052026")

    (record,) = result["forecasts"]
    assert record["forecast_id"] == "al052026-003_5day_pts"
    assert record["title"] == "SARAH +12 h"
    assert record["storm_name"] == "SARAH"
    assert record["forecast_hours"] == 12
    assert record["forecast_valid_time"] == "2026120612"
    assert record["advisory_number"] == 3
    assert record["max_wind_knots"] == 75
    assert record["gust_knots"] == 90
    assert record["latitude"] == 25.25
    assert record["longitude"] == -75.5


# spec: CONN-WEATHER-OBSERVATIONS-MCP-R001
@pytest.mark.spec("CONN-WEATHER-OBSERVATIONS-MCP-R001")
@pytest.mark.parametrize(
    "name",
    [
        "al52026",
        "al0520267",
        "AL052026",
        "wl052026",
        "atlc;drop",
        "al052026'",
        "",
        "al052026\n",
    ],
)
def test_an_argument_outside_the_nhc_character_set_refuses(name: str) -> None:
    with pytest.raises(RefusalError) as caught:
        Api(MagicMock()).get_advisory_forecasts(name)
    assert caught.value.reason == "UNKNOWN_BASIN_OR_STORM"


# spec: CONN-WEATHER-OBSERVATIONS-MCP-R001
@pytest.mark.spec("CONN-WEATHER-OBSERVATIONS-MCP-R001")
@pytest.mark.parametrize(
    ("basin", "prefix"), [("atlc", "al"), ("epac", "ep"), ("cpac", "cp")]
)
def test_basin_names_widen_to_their_prefix(basin: str, prefix: str) -> None:
    http = MagicMock()
    http.get.return_value.json.return_value = {"features": []}
    api = Api(http)

    api.get_advisory_forecasts(basin)

    _, kwargs = http.get.call_args
    assert kwargs["params"]["where"] == f"idp_source LIKE '{prefix}%'"


# spec: CONN-WEATHER-OBSERVATIONS-MCP-R001
@pytest.mark.spec("CONN-WEATHER-OBSERVATIONS-MCP-R001")
def test_point_observation_reads_the_open_meteo_service() -> None:
    http = MagicMock()
    api = Api(http)

    api.get_point_observation(47.6, -122.3)

    http.get.assert_called_once_with(
        POINT_OBSERVATION_URL,
        params={
            "latitude": 47.6,
            "longitude": -122.3,
            "current": POINT_CURRENT_FIELDS,
            "timezone": "auto",
        },
    )


# spec: CONN-WEATHER-OBSERVATIONS-MCP-R001
@pytest.mark.spec("CONN-WEATHER-OBSERVATIONS-MCP-R001")
@pytest.mark.parametrize(
    ("latitude", "longitude"),
    [(91.0, 0.0), (-91.0, 0.0), (0.0, 181.0), (0.0, -181.0)],
)
def test_coordinates_outside_their_ranges_refuse(
    latitude: float, longitude: float
) -> None:
    with pytest.raises(RefusalError) as caught:
        Api(MagicMock()).get_point_observation(latitude, longitude)
    assert caught.value.reason == "OUT_OF_RANGE_COORDINATES"


# spec: CONN-WEATHER-OBSERVATIONS-MCP-R002
@pytest.mark.spec("CONN-WEATHER-OBSERVATIONS-MCP-R002")
def test_the_declared_sources_map_onto_the_geospatial_classes() -> None:
    sources = _sources_by_id()

    storms = sources["weather_nhc_storms"]
    assert storms["record_type"] == "CycloneAdvisoryEvent"
    assert storms["records_path"] == "activeStorms"
    assert storms["id_field"] == "id"
    assert storms["title_field"] == "name"
    assert storms["tool"] == "weather_observations_get_current_storms"
    assert storms["mapping"]["ontology_class"] == "CycloneAdvisoryEvent"
    assert storms["mapping"]["fields"] == {"eventMagnitude": "intensity"}

    forecasts = sources["weather_nhc_forecasts"]
    assert forecasts["record_type"] == "Prediction"
    assert forecasts["records_path"] == "forecasts"
    assert forecasts["id_field"] == "forecast_id"
    assert forecasts["title_field"] == "title"
    assert forecasts["tool"] == "weather_observations_get_advisory_forecasts"
    assert forecasts["mapping"]["ontology_class"] == "Prediction"
    assert forecasts["mapping"]["fields"] == {"predictedFor": "forecast_valid_time"}

    assert len(sources) == 2


# spec: CONN-WEATHER-OBSERVATIONS-MCP-R003
@pytest.mark.spec("CONN-WEATHER-OBSERVATIONS-MCP-R003")
def test_the_ontology_declares_only_sync_bookkeeping() -> None:
    body = (PKG / "ontology" / "weather-observations.ttl").read_text(encoding="utf-8")

    assert ":WeatherObservationsSyncRun a owl:Class" in body
    assert "rdfs:subClassOf core:Event" in body
    for domain_class in (
        ":CycloneAdvisoryEvent a",
        ":Prediction a",
        ":Fix a",
        ":Track a",
        ":Person a",
    ):
        assert domain_class not in body, f"the connector re-declares {domain_class}"


# spec: CONN-WEATHER-OBSERVATIONS-MCP-R004
@pytest.mark.spec("CONN-WEATHER-OBSERVATIONS-MCP-R004")
def test_the_connector_never_tracks_a_person() -> None:
    for entry in _source_entries(SOURCES):
        assert "person" not in entry["record_type"].lower()
        assert "person" not in entry["mapping"]["ontology_class"].lower()
    for location in LOCATIONS:
        assert all("person" not in held.lower() for held in location.holds)
    body = (PKG / "ontology" / "weather-observations.ttl").read_text(encoding="utf-8")
    assert ":Person" not in body
