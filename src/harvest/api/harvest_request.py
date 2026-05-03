"""Core Harvest API request client."""

import logging
from typing import Any

from core.api.errors import MCPAPIError, parse_retry_after, safe_error_message
from core.api.request_context import get_request_id, new_request_id
from core.api.retry import with_retry
from core.http_client import get_harvest_http_client
from harvest.config import HARVEST_API_BASE_URL, get_harvest_credentials

logger = logging.getLogger(__name__)


async def harvest_request(
    path: str,
    params: dict[str, Any] | None = None,
    method: str = "GET",
) -> dict[str, Any]:
    """Make a request to the Harvest API.

    Args:
        path: The API endpoint path (without base URL)
        params: Query parameters or request body
        method: HTTP method (GET, POST, PATCH, etc.)

    Returns:
        Parsed JSON response from the API

    Raises:
        MCPAPIError: If the API returns a non-2xx status code
    """
    request_id = get_request_id() or new_request_id()
    account_id, access_token = await get_harvest_credentials()

    headers = {
        "Harvest-Account-Id": account_id,
        "Authorization": f"Bearer {access_token}",
        "User-Agent": "Harvest MCP Server",
        "Content-Type": "application/json",
        "X-Request-ID": request_id,
    }

    url = f"{HARVEST_API_BASE_URL}/{path}"
    logger.debug("[%s] %s %s", request_id, method, url)

    async def _do_request() -> dict[str, Any]:
        """Perform one HTTP call and map non-success statuses to ``MCPAPIError``."""
        client = get_harvest_http_client()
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
                provider="Harvest",
                retry_after=parse_retry_after(response.headers.get("Retry-After")),
            )

        return response.json()

    return await with_retry(_do_request)
