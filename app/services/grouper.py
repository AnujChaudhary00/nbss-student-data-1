"""Groups articles that cover the same story using title similarity."""

from app.models.article import Article
from app.services.dedup import similarity

SIMILARITY_THRESHOLD = 0.55

def group_articles(articles: list[Article]) -> dict[int, list[Article]]:
    groups: dict[int, list[Article]] = {}
    group_id = 0
    article_group: dict[int, int] = {}

    for art in articles:
        assigned = False
        for gid, members in groups.items():
            rep = members[0]
            if similarity(art.title, rep.title) >= SIMILARITY_THRESHOLD:
                groups[gid].append(art)
                article_group[art.id] = gid
                assigned = True
                break
        if not assigned:
            groups[group_id] = [art]
            article_group[art.id] = group_id
            group_id += 1

    return groups
