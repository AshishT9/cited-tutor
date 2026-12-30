"""The only module that reads the environment. Validated once, at startup."""

import logging
import os
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

from src.utils.exceptions import ConfigError

logger = logging.getLogger(__name__)


class Settings(BaseModel):
    app_env: Literal["local", "dev", "test", "prod"] = "local"
    service_name: str = "cited-tutor"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    model_name: str = "gemini-flash-latest"
    notes_path: Path = Path("notes")
    max_llm_calls: int = Field(default=6, ge=1, le=50)
    max_attempts: int = Field(default=2, ge=1, le=5)


def _has_gemini_credentials() -> bool:
    # The Google SDK reads these itself; we only check that one is present.
    names = ("GOOGLE_API_KEY", "GEMINI_API_KEY", "GOOGLE_GENAI_USE_VERTEXAI")
    return any(os.environ.get(name) for name in names)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    values = {
        name: os.environ[name.upper()]
        for name in Settings.model_fields
        if os.environ.get(name.upper())
    }
    try:
        settings = Settings.model_validate(values)
    except ValidationError as exc:
        names = sorted({str(e["loc"][0]).upper() for e in exc.errors()})
        logger.error("Invalid configuration", extra={"settings": names})
        raise ConfigError(f"Missing or invalid settings: {', '.join(names)}") from None
    if not _has_gemini_credentials():
        if settings.app_env in ("dev", "prod"):
            raise ConfigError("No Gemini credentials: set GOOGLE_API_KEY")
        logger.warning("No Gemini credentials; questions will fail")
    return settings
