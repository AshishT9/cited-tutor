import pytest

from src.orchestrator import create_app
from src.utils.exceptions import ConfigError
from tests.support import make_settings


def test_startup_fails_without_notes(tmp_path):
    settings = make_settings().model_copy(update={"notes_path": tmp_path})
    with pytest.raises(ConfigError):
        create_app(settings)
