"""Forecast provider configuration and credential resolution."""

from __future__ import annotations

from core.accounts import discover_accounts
from harvest.config import harvest_settings

# Base URL for the Forecast REST API (HTTPS JSON).
FORECAST_API_BASE_URL = "https://api.forecastapp.com"


async def get_forecast_credentials() -> tuple[str, str]:
    """Return Forecast account ID plus the Harvest personal access token.

    The Forecast account ID always comes from the Harvest identity API
    (`discover_accounts`); there is no separate env override.
    """
    access_token = harvest_settings.access_token
    if not access_token:
        raise ValueError(
            "Missing credentials. Set HARVEST_ACCESS_TOKEN environment variable."
        )

    accounts = await discover_accounts(access_token)
    if not accounts.forecast_account_id:
        raise ValueError(
            "No Forecast account found for this Harvest access token. "
            "Your Harvest account may not have Forecast enabled."
        )

    return accounts.forecast_account_id, access_token
