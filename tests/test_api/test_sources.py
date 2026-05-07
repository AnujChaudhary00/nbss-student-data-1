def test_list_sources_empty(client):
    resp = client.get("/sources/")
    assert resp.status_code == 200
    assert resp.json() == []


def test_create_source(client):
    payload = {
        "name": "Reuters",
        "url": "https://feeds.reuters.com/news/topnews",
        "category": "world",
        "source_type": "rss",
        "reliability_score": 0.95,
        "is_active": True,
    }
    resp = client.post("/sources/", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "Reuters"
    assert data["id"] is not None


def test_create_and_list_sources(client):
    client.post("/sources/", json={"name": "BBC", "url": "u1", "category": "world"})
    client.post("/sources/", json={"name": "CNN", "url": "u2", "category": "india"})
    resp = client.get("/sources/")
    assert len(resp.json()) == 2


def test_toggle_source_deactivates(client):
    payload = {"name": "X", "url": "u", "category": "world"}
    src_id = client.post("/sources/", json=payload).json()["id"]
    resp = client.patch(f"/sources/{src_id}/toggle")
    assert resp.status_code == 200
    assert resp.json()["is_active"] is False


def test_toggle_source_reactivates(client):
    payload = {"name": "X", "url": "u", "category": "world"}
    src_id = client.post("/sources/", json=payload).json()["id"]
    client.patch(f"/sources/{src_id}/toggle")  # deactivate
    resp = client.patch(f"/sources/{src_id}/toggle")  # reactivate
    assert resp.json()["is_active"] is True


def test_delete_source(client):
    payload = {"name": "Del", "url": "u", "category": "world"}
    src_id = client.post("/sources/", json=payload).json()["id"]
    resp = client.delete(f"/sources/{src_id}")
    assert resp.status_code == 200
    assert client.get("/sources/").json() == []


def test_delete_nonexistent_source(client):
    resp = client.delete("/sources/9999")
    assert resp.status_code == 404
