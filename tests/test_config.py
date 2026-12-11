"""Tests for aprism.config.Settings.

Every test clears APRISM_* variables and passes ``_env_file`` explicitly so a
developer's shell environment or real ``.env`` cannot leak into results.
"""

import os
from importlib.metadata import version
from pathlib import Path

import pytest
from pydantic import ValidationError

import aprism
from aprism.config import Settings


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in list(os.environ):
        if key.upper().startswith("APRISM_"):
            monkeypatch.delenv(key)


def test_defaults_without_env_or_file() -> None:
    settings = Settings(_env_file=None)
    assert settings.environment == "development"
    assert settings.log_level == "INFO"


def test_env_var_overrides_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APRISM_ENVIRONMENT", "test")
    assert Settings(_env_file=None).environment == "test"


def test_dotenv_file_is_read(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("APRISM_LOG_LEVEL=DEBUG\n")
    assert Settings(_env_file=env_file).log_level == "DEBUG"


def test_invalid_value_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APRISM_LOG_LEVEL", "LOUD")
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_unknown_key_in_dotenv_is_rejected(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("APRISM_LOG_LEVL=DEBUG\n")  # deliberate typo
    with pytest.raises(ValidationError):
        Settings(_env_file=env_file)


def test_unprefixed_env_var_is_ignored(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    assert Settings(_env_file=None).log_level == "INFO"


def test_settings_are_frozen() -> None:
    settings = Settings(_env_file=None)
    with pytest.raises(ValidationError):
        settings.log_level = "DEBUG"  # type: ignore[misc]


def test_package_version_matches_metadata() -> None:
    assert aprism.__version__ == version("a-prism")
