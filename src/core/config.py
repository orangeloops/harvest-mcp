"""Shared settings for the local MCP server.

Loads `.env` → `.env.${APP_ENV}` → `.env.${APP_ENV}.local` (priority
ascending) at first import and exposes `core_settings`. Provider-specific
settings live in `src/<provider>/config.py` with their own `env_prefix`.

Importing this module is the single side-effect that boots the env stack.
Other modules should never call `load_dotenv` directly.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_ROOT = Path(__file__).resolve().parents[2]


def _load_env_files() -> None:
    """Load environment files in priority order.

    Order (lowest → highest priority):
      1. ``.env``                     — all variables, safe defaults (committed)
      2. ``.env.<APP_ENV>``           — env-specific non-secret values (committed)
      3. ``.env.<APP_ENV>.local``     — env-specific secrets and overrides (gitignored)
    """
    app_env = os.environ.get("APP_ENV", "development")

    load_dotenv(_ROOT / ".env", override=True)
    load_dotenv(_ROOT / f".env.{app_env}", override=True)
    load_dotenv(_ROOT / f".env.{app_env}.local", override=True)


_load_env_files()


class CoreSettings(BaseSettings):
    """Shared settings (no provider prefix).

    Reads from `os.environ` after `_load_env_files()` has populated it.
    Provider-specific settings live in their own classes with `env_prefix`.
    """

    model_config = SettingsConfigDict(env_file=None, extra="ignore")

    app_env: str = "development"
    log_level: str = "INFO"

    @field_validator("log_level", mode="before")
    @classmethod
    def _validate_log_level(cls, v: str | None) -> str:
        """Normalize ``log_level`` to an uppercase logging level name."""
        if not v:
            return "INFO"
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR"}
        upper = v.upper()
        if upper not in allowed:
            raise ValueError(f"log_level must be one of {allowed}, got {v!r}")
        return upper


core_settings = CoreSettings()
