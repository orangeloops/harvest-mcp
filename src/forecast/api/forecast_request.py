"""Core Forecast API request client."""

import logging
from typing import Any

from core.api.errors import MCPAPIError, parse_retry_after, safe_error_message
from core.api.request_context import get_request_id, new_request_id
from core.api.retry import with_retry
from core.http_client import get_forecast_http_client
from forecast.config import FORECAST_API_BASE_URL, get_forecast_credentials

logger = logging.getLogger(__name__)


async def forecast_request(
    path: str,
    params: dict[str, Any] | None = None,
    method: str = "GET",
) -> dict[str, Any]:
    """Execute an authenticated request against the Forecast API and return JSON.

    Uses the managed Forecast HTTP client, Harvest-derived credentials,
    and shared retry logic.

    Args:
        path: API path relative to the Forecast base URL (leading slash optional).
        params: Query string parameters for GET, or JSON body for non-GET methods.
        method: HTTP method (GET, POST, PATCH, DELETE, ...).

    Returns:
        Parsed JSON object from a successful (2xx) response body.

    Raises:
        MCPAPIError: When the upstream response status is not 200 or 201.
    """
    request_id = get_request_id() or new_request_id()
    account_id, access_token = await get_forecast_credentials()

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Forecast-Account-Id": account_id,
        "Content-Type": "application/json",
        "X-Request-ID": request_id,
    }

    url = f"{FORECAST_API_BASE_URL.rstrip('/')}/{path.lstrip('/')}"
    logger.debug("[%s] %s %s", request_id, method, url)

    async def _do_request() -> dict[str, Any]:
        """Send the HTTP request and return parsed JSON or raise ``MCPAPIError``."""
        client = get_forecast_http_client()
        if method == "GET":
            response = await client.get(url, headers=headers, params=params)
        else:
            response = await client.request(method, url, headers=headers, json=params)

        if response.status_code not in (200, 201):
            logger.warning(
                "[%s] %s %s → %d",
                request_id,
                method,
                url,
                response.status_code,
            )
            logger.debug("[%s] response body: %s", request_id, response.text)
            raise MCPAPIError(
                status_code=response.status_code,
                message=safe_error_message(response),
                provider="Forecast",
                retry_after=parse_retry_after(response.headers.get("Retry-After")),
            )

        return response.json()

    return await with_retry(_do_request)
