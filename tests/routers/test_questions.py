from fastapi.testclient import TestClient

from src.orchestrator import create_app
from tests.support import DraftingLlm, make_settings


def test_ask(client):
    body = client.post("/ask", json={"question": "Does it scale to zero?"}).json()
    assert body["grounded"] and body["sources"][0]["title"] == "Cloud Run"


def test_bad_question(client):
    assert client.post("/ask", json={"question": ""}).status_code == 422


def test_model_failure_is_a_clean_502():
    looping = DraftingLlm(calls=[("search_notes", {"query": "x"})] * 50, drafts=["x"])
    with TestClient(create_app(make_settings(), looping)) as http:
        response = http.post("/ask", json={"question": "Why?"})
    assert response.status_code == 502 and response.json()["code"] == "upstream_error"
