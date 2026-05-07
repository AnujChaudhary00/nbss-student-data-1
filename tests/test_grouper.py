from unittest.mock import MagicMock

from app.services.grouper import group_articles


def _article(id_, title, category="world"):
    a = MagicMock()
    a.id = id_
    a.title = title
    a.category = category
    return a


def test_single_article_forms_one_group():
    groups = group_articles([_article(1, "Earthquake hits Japan")])
    assert len(groups) == 1


def test_similar_titles_grouped_together():
    articles = [
        _article(1, "India signs trade agreement with US"),
        _article(2, "India signs trade deal with United States"),
        _article(3, "Asteroid discovered near Mars"),
    ]
    groups = group_articles(articles)
    assert len(groups) == 2


def test_dissimilar_titles_form_separate_groups():
    articles = [
        _article(1, "Football World Cup final"),
        _article(2, "New vaccine approved for dengue"),
    ]
    groups = group_articles(articles)
    assert len(groups) == 2


def test_empty_list_returns_empty_dict():
    assert group_articles([]) == {}


def test_all_similar_articles_in_one_group():
    articles = [
        _article(1, "India signs trade deal"),
        _article(2, "India signs trade agreement"),
        _article(3, "India signs new trade deal"),
    ]
    groups = group_articles(articles)
    assert len(groups) == 1
