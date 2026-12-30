def test_page_is_served(client):
    response = client.get("/")
    assert response.headers["content-type"].startswith("text/html")
    assert "Cited Tutor" in response.text
