"""MCP connector for the NOAA/NHC weather feeds."""

from scion_sdk.connector import Connector

from .api_client import Api
from .auth import get_client

connector = Connector(
    api=Api,
    get_client=get_client,
    instructions=(
        "Operate the NOAA/NHC weather feeds. Read the current storms and the "
        "advisory forecasts; the feeds are public documents — never invent a "
        "storm or a forecast position they do not report."
    ),
)
