"""Scores story groups by importance."""

from app.models.article import Article
from app.models.source import NewsSource

CATEGORY_PRIORITY = {
    "india": 1.0,
    "world": 0.95,
    "business": 0.85,
    "technology": 0.80,
    "sports": 0.70,
}

def score_group(articles: list[Article], sources: dict[int, NewsSource]) -> float:
    source_count = len({a.source_id for a in articles})
    avg_reliability = sum(
        sources[a.source_id].reliability_score for a in articles if a.source_id in sources
    ) / max(len(articles), 1)
    category_bonus = CATEGORY_PRIORITY.get(articles[0].category, 0.5)
    return round(source_count * 0.4 + avg_reliability * 0.4 + category_bonus * 0.2, 4)
