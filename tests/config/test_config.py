import pytest

from src.config.config import get_settings
from src.utils.exceptions import ConfigError


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    for name in ("APP_ENV", "GOOGLE_API_KEY", "GEMINI_API_KEY", "GOOGLE_GENAI_USE_VERTEXAI"):
        monkeypatch.delenv(name, raising=False)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_reads_environment(monkeypatch):
    monkeypatch.setenv("MAX_ATTEMPTS", "3")
    assert get_settings().max_attempts == 3


def test_names_the_bad_setting(monkeypatch):
    monkeypatch.setenv("MAX_ATTEMPTS", "zero")
    with pytest.raises(ConfigError, match="MAX_ATTEMPTS"):
        get_settings()


def test_production_needs_gemini_credentials(monkeypatch):
    monkeypatch.setenv("APP_ENV", "prod")
    with pytest.raises(ConfigError, match="GOOGLE_API_KEY"):
        get_settings()
