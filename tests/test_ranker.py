from unittest.mock import MagicMock

from app.services.ranker import score_group


def _source(id_, reliability=0.8, category="world"):
    s = MagicMock()
    s.id = id_
    s.reliability_score = reliability
    s.category = category
    return s


def _article(source_id, category="world"):
    a = MagicMock()
    a.source_id = source_id
    a.category = category
    return a


def test_score_returns_float():
    sources = {1: _source(1)}
    result = score_group([_article(1)], sources)
    assert isinstance(result, float)


def test_score_increases_with_more_sources():
    sources = {1: _source(1, 0.9, "india"), 2: _source(2, 0.9, "india")}
    single = [_article(1, "india")]
    double = [_article(1, "india"), _article(2, "india")]
    assert score_group(double, sources) > score_group(single, sources)


def test_score_increases_with_higher_reliability():
    sources_low = {1: _source(1, 0.2)}
    sources_high = {1: _source(1, 0.9)}
    assert score_group([_article(1)], sources_high) > score_group([_article(1)], sources_low)


def test_score_handles_missing_source_id():
    # Article with source_id not in sources_map should not crash
    result = score_group([_article(99)], {})
    assert result >= 0.0
