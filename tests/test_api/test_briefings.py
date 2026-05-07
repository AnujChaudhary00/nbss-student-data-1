from unittest.mock import patch

from app.models.briefing import Briefing


def test_list_briefings_empty(client):
    resp = client.get("/briefings/")
    assert resp.status_code == 200
    assert resp.json() == []


def test_list_briefings_returns_all(client, session):
    session.add(Briefing(status="draft"))
    session.add(Briefing(status="approved"))
    session.commit()
    resp = client.get("/briefings/")
    assert len(resp.json()) == 2


@patch("app.api.briefings._run_pipeline_in_background")
def test_trigger_fetch_queues_job(mock_pipeline, client):
    resp = client.post("/briefings/fetch")
    assert resp.status_code == 200
    assert "queued" in resp.json()["message"].lower()
