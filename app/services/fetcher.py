import hashlib
import logging
from datetime import datetime

import feedparser
from sqlmodel import Session, select

from app.models.article import Article
from app.models.source import NewsSource

logger = logging.getLogger(__name__)

def _content_hash(title: str, url: str) -> str:
    return hashlib.sha256(f"{title}|{url}".encode()).hexdigest()

def fetch_rss(source: NewsSource, session: Session) -> int:
    """Fetch articles from an RSS feed; returns count of new articles saved."""
    saved = 0
    try:
        feed = feedparser.parse(source.url)
        for entry in feed.entries:
            url = entry.get("link", "")
            title = entry.get("title", "")
            ch = _content_hash(title, url)
            existing = session.exec(
                select(Article).where(Article.content_hash == ch)
            ).first()
            if existing:
                continue
            pub = entry.get("published_parsed")
            article = Article(
                source_id=source.id,
                title=title,
                url=url,
                content=entry.get("summary", ""),
                published_at=datetime(*pub[:6]) if pub else None,
                category=source.category,
                content_hash=ch,
            )
            session.add(article)
            saved += 1
        session.commit()
    except Exception as exc:
        logger.error("Failed to fetch %s: %s", source.url, exc)
    return saved

def run_fetch_job(session: Session) -> dict:
    """Fetch from all active sources; returns a per-source result log."""
    sources = session.exec(select(NewsSource).where(NewsSource.is_active)).all()
    results = {}
    for src in sources:
        if src.source_type == "rss":
            count = fetch_rss(src, session)
            results[src.name] = {"status": "ok", "new_articles": count}
        else:
            results[src.name] = {"status": "skipped", "reason": "non-rss not implemented"}
    return results
