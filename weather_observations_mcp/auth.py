"""The one place the Weather Observations client is declared, from SDK components."""

from scion_sdk.auth.declare import NoAuth, client_factory

from .api_client import Api

# The NHC feeds are public documents: no outbound authentication. Auth scheme,
# TLS profile, delegation, retries and credential rotation are SDK components.
_http = client_factory(
    url_env="WEATHER_OBSERVATIONS_BASE_URL",
    auth=NoAuth(),
    tls="weather-observations",
    delegation=False,
)


def get_client() -> Api:
    """Return the Weather Observations client over the SDK-governed HTTP client."""
    return Api(_http())
