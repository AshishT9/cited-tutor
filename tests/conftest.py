import pytest
from fastapi.testclient import TestClient

from src.orchestrator import create_app
from src.retrieval.bm25_index import Bm25Index
from src.retrieval.notes_loader import load_notes
from tests.support import GOOD, NOTES, drafting, make_settings


@pytest.fixture
def index():
    return Bm25Index(load_notes(NOTES))


@pytest.fixture
def client():
    with TestClient(create_app(make_settings(), drafting(GOOD))) as http:
        yield http
