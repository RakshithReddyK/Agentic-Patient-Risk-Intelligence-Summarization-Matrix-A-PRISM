"""Application configuration loaded from ``APRISM_``-prefixed environment variables.

Construct ``Settings()`` once at the application entry point and pass it to the
components that need it (dependency injection). There is no module-level singleton.
"""

from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Validated, immutable runtime settings.

    ``extra="forbid"`` makes an unknown key in the ``.env`` file (e.g. a typo) fail
    loudly instead of being silently ignored.
    """

    model_config = SettingsConfigDict(
        env_prefix="APRISM_",
        env_file=".env",
        extra="forbid",
        frozen=True,
    )

    environment: Literal["development", "test", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
