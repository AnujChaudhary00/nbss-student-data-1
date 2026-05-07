from app.models.briefing import Briefing
from app.models.story import Story


def test_approve_briefing(client, session):
    b = Briefing(status="draft")
    session.add(b)
    session.commit()
    session.refresh(b)

    resp = client.patch(f"/review/briefings/{b.id}/approve", json={"approved_by": "editor1"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "approved"
    assert data["approved_by"] == "editor1"
    assert data["approved_at"] is not None


def test_approve_sets_default_approved_by(client, session):
    b = Briefing(status="draft")
    session.add(b)
    session.commit()
    session.refresh(b)

    resp = client.patch(f"/review/briefings/{b.id}/approve", json={})
    assert resp.json()["approved_by"] == "admin"


def test_reject_briefing(client, session):
    b = Briefing(status="draft")
    session.add(b)
    session.commit()
    session.refresh(b)

    resp = client.patch(f"/review/briefings/{b.id}/reject", params={"reason": "Low quality"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "rejected"


def test_approve_nonexistent_briefing(client):
    resp = client.patch("/review/briefings/9999/approve", json={"approved_by": "x"})
    assert resp.status_code == 404


def test_reject_nonexistent_briefing(client):
    resp = client.patch("/review/briefings/9999/reject")
    assert resp.status_code == 404


def test_edit_story_headline(client, session):
    story = Story(category="world", neutral_headline="Old headline")
    session.add(story)
    session.commit()
    session.refresh(story)

    resp = client.patch(f"/review/stories/{story.id}", json={"neutral_headline": "New headline"})
    assert resp.status_code == 200
    assert resp.json()["neutral_headline"] == "New headline"


def test_edit_story_summary(client, session):
    story = Story(category="world", summary="Old summary")
    session.add(story)
    session.commit()
    session.refresh(story)

    resp = client.patch(f"/review/stories/{story.id}", json={"summary": "New summary"})
    assert resp.json()["summary"] == "New summary"


def test_edit_nonexistent_story(client):
    resp = client.patch("/review/stories/9999", json={"neutral_headline": "x"})
    assert resp.status_code == 404
