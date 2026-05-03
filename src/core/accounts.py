"""Harvest account discovery via the identity API.

Calls GET https://id.getharvest.com/api/v2/accounts to discover
account IDs for both Harvest and Forecast products.
"""

from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass

from core.cache.cache_manager import (
    get_cache,
    set_cache_with_ttl,
)
from core.http_client import get_identity_http_client

# Cache lifetime for identity account discovery (seconds).
DEFAULT_TTL = 5 * 60

# Cache bucket label for identity lookups (see ``core.cache.cache_manager``).
_PROVIDER_ID = "harvest"
# Namespace prefix for cache keys storing identity API results.
_CACHE_KEY_PREFIX = "accounts:"


@dataclass(frozen=True)
class HarvestAccounts:
    """Account IDs and user info discovered from the Harvest identity API.

    Attributes:
        harvest_account_id: Harvest product account id, if returned by identity API.
        forecast_account_id: Forecast product account id, if returned by identity API.
        user_id: Authenticated Harvest user id from the identity payload.
        user_email: Authenticated user email from the identity payload.
    """

    harvest_account_id: str | None
    forecast_account_id: str | None
    user_id: int | None
    user_email: str | None


async def discover_accounts(access_token: str) -> HarvestAccounts:
    """Discover account IDs by calling the Harvest identity API.

    Results are cached via cache_manager (per-user).
    When user context is unavailable (e.g. during token verification
    in HTTP mode), caching is skipped gracefully.

    Args:
        access_token: Harvest personal access token.

    Returns:
        HarvestAccounts with discovered account IDs.

    Raises:
        ValueError: If the token is invalid or the API call fails.
    """
    cache_key = (
        f"{_CACHE_KEY_PREFIX}{hashlib.sha256(access_token.encode()).hexdigest()[:16]}"
    )
    cached = await get_cache(_PROVIDER_ID, cache_key)
    if cached is not None:
        return HarvestAccounts(**cached)

    client = get_identity_http_client()
    response = await client.get(
        "https://id.getharvest.com/api/v2/accounts",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    if response.status_code != 200:
        raise ValueError(
            f"Failed to discover Harvest accounts (HTTP {response.status_code}). "
            "Check that HARVEST_ACCESS_TOKEN is valid."
        )

    data = response.json()
    user = data.get("user", {})
    accounts = data.get("accounts", [])

    harvest_account_id: str | None = None
    forecast_account_id: str | None = None

    for account in accounts:
        product = account.get("product", "")
        account_id = str(account.get("id", ""))
        if product == "harvest" and harvest_account_id is None:
            harvest_account_id = account_id
        elif product == "forecast" and forecast_account_id is None:
            forecast_account_id = account_id

    result = HarvestAccounts(
        harvest_account_id=harvest_account_id,
        forecast_account_id=forecast_account_id,
        user_id=user.get("id"),
        user_email=user.get("email"),
    )
    await set_cache_with_ttl(_PROVIDER_ID, cache_key, asdict(result), DEFAULT_TTL)
    return result
