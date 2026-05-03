"""Harvest provider configuration and credential resolution."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict

# Importing core settings triggers `.env` loading once for the whole app.
from core.config import core_settings as _core_settings

# Ensure ``CoreSettings`` (and dotenv) load before Harvest env vars are read.
_ENV_LOADED = _core_settings.app_env

# Base URL for Harvest API v2 JSON endpoints (see ``harvest_request``).
HARVEST_API_BASE_URL = "https://api.harvestapp.com/v2"


class HarvestSettings(BaseSettings):
    """Harvest personal access token settings (env_prefix=HARVEST_)."""

    model_config = SettingsConfigDict(
        env_prefix="HARVEST_",
        env_file=None,
        extra="ignore",
    )

    account_id: str = ""
    access_token: str = ""


harvest_settings = HarvestSettings()


async def get_harvest_credentials() -> tuple[str, str]:
    """Return Harvest credentials from environment settings."""
    account_id = harvest_settings.account_id
    access_token = harvest_settings.access_token

    if not account_id or not access_token:
        raise ValueError(
            "Missing Harvest API credentials. "
            "Set HARVEST_ACCOUNT_ID and HARVEST_ACCESS_TOKEN environment variables."
        )

    return account_id, access_token
