from unittest.mock import MagicMock, patch

from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.models.article import Article
from app.models.source import NewsSource
from app.services.fetcher import fetch_rss, run_fetch_job


def _make_engine():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    return engine


def _make_source(session):
    src = NewsSource(name="TestFeed", url="https://feeds.test.com/rss", category="world")
    session.add(src)
    session.commit()
    session.refresh(src)
    return src


def _feed_entry(title="Test Article", link="https://test.com/1", summary="Content"):
    entry = MagicMock()
    entry.get = lambda key, default="": {
        "title": title,
        "link": link,
        "summary": summary,
        "published_parsed": None,
    }.get(key, default)
    return entry


@patch("app.services.fetcher.feedparser.parse")
def test_fetch_rss_saves_new_article(mock_parse):
    engine = _make_engine()
    mock_parse.return_value.entries = [_feed_entry()]

    with Session(engine) as session:
        src = _make_source(session)
        count = fetch_rss(src, session)
        assert count == 1
        articles = session.exec(
            __import__("sqlmodel").select(Article)
        ).all()
        assert len(articles) == 1
        assert articles[0].title == "Test Article"


@patch("app.services.fetcher.feedparser.parse")
def test_fetch_rss_skips_duplicates(mock_parse):
    engine = _make_engine()
    mock_parse.return_value.entries = [_feed_entry(), _feed_entry()]

    with Session(engine) as session:
        src = _make_source(session)
        count1 = fetch_rss(src, session)
        count2 = fetch_rss(src, session)
        assert count1 == 1
        assert count2 == 0


@patch("app.services.fetcher.feedparser.parse")
def test_run_fetch_job_only_active_sources(mock_parse):
    engine = _make_engine()
    mock_parse.return_value.entries = [_feed_entry()]

    with Session(engine) as session:
        active = NewsSource(name="Active", url="u1", category="world", is_active=True)
        inactive = NewsSource(name="Inactive", url="u2", category="world", is_active=False)
        session.add_all([active, inactive])
        session.commit()
        results = run_fetch_job(session)
        assert "Active" in results
        assert "Inactive" not in results
