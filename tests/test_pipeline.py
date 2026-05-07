import json
from unittest.mock import patch

from app.models.article import Article
from app.models.briefing import Briefing
from app.models.source import NewsSource
from app.models.story import Story
from app.services.pipeline import run_full_pipeline

MOCK_SUMMARY = {
    "neutral_headline": "Test Headline",
    "summary": "Test summary.",
    "why_it_matters": "It matters.",
    "key_facts": ["Fact 1", "Fact 2"],
    "confidence_level": 0.9,
    "bias_warning": None,
    "sensitive_topic": False,
}

MOCK_BIAS = {"issues": [], "clean": True}


@patch("app.services.pipeline.run_fetch_job", return_value={})
@patch("app.services.pipeline.summarize_story", return_value=MOCK_SUMMARY)
@patch("app.services.pipeline.check_bias", return_value=MOCK_BIAS)
def test_pipeline_creates_story_and_briefing(mock_bias, mock_summarize, mock_fetch, session):
    src = NewsSource(name="Reuters", url="u", category="world")
    session.add(src)
    session.commit()
    session.refresh(src)

    a1 = Article(
        source_id=src.id,
        title="India signs trade deal with US",
        url="u1",
        category="world",
        content_hash="h1",
    )
    a2 = Article(
        source_id=src.id,
        title="India signs trade deal with United States",
        url="u2",
        category="world",
        content_hash="h2",
    )
    session.add_all([a1, a2])
    session.commit()

    result = run_full_pipeline(session)

    assert result["stories_created"] >= 1
    assert result["briefing_id"] is not None

    briefing = session.get(Briefing, result["briefing_id"])
    assert briefing is not None
    story_ids = json.loads(briefing.story_ids_json)
    assert len(story_ids) >= 1

    story = session.get(Story, story_ids[0])
    assert story.neutral_headline == "Test Headline"
    assert story.rank_score > 0


@patch("app.services.pipeline.run_fetch_job", return_value={})
def test_pipeline_with_no_articles_returns_zero_stories(mock_fetch, session):
    result = run_full_pipeline(session)
    assert result["stories_created"] == 0
    assert "briefing_id" not in result


@patch("app.services.pipeline.run_fetch_job", return_value={})
@patch("app.services.pipeline.summarize_story", side_effect=Exception("Claude API error"))
def test_pipeline_continues_on_single_group_failure(mock_summarize, mock_fetch, session):
    src = NewsSource(name="BBC", url="u", category="world")
    session.add(src)
    session.commit()
    session.refresh(src)

    a1 = Article(source_id=src.id, title="Story A", url="u1", category="world", content_hash="ha")
    a2 = Article(
        source_id=src.id, title="Unrelated story B", url="u2", category="world", content_hash="hb"
    )
    session.add_all([a1, a2])
    session.commit()

    # Should not raise even if summarize_story always fails
    result = run_full_pipeline(session)
    assert result["stories_created"] == 0
    assert result["briefing_id"] is not None
