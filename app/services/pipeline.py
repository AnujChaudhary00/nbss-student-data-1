"""
Full NewsBrief pipeline orchestrator.

Data flow:
  1. run_fetch_job()         -> new Article rows persisted
  2. group_articles()        -> Dict[group_id, List[Article]] (in-memory)
  3. write story_group_id    -> Article rows updated in DB (committed)
  4. score_group()           -> float per group
  5. sort + slice            -> top N groups (settings.max_top_stories)
  6. summarize_story()       -> dict with headline, summary, etc.
  7. check_bias()            -> dict with issues, clean flag
  8. Story()                 -> persisted to DB
  9. build_carousel_content() -> slides dict
 10. CarouselDraft()         -> persisted to DB
 11. Briefing()              -> committed with story_ids_json
"""
import json
import logging
from datetime import UTC, datetime

from sqlmodel import Session, select

from app.config import settings
from app.models.article import Article
from app.models.briefing import Briefing, CarouselDraft
from app.models.source import NewsSource
from app.models.story import Story
from app.services.bias_checker import check_bias
from app.services.carousel import build_carousel_content
from app.services.fetcher import run_fetch_job
from app.services.grouper import group_articles
from app.services.ranker import score_group
from app.services.summarizer import summarize_story

logger = logging.getLogger(__name__)


def run_full_pipeline(session: Session) -> dict:
    """Run the complete NewsBrief pipeline. Returns a summary dict."""

    # Step 1: Fetch new articles from all active sources
    fetch_results = run_fetch_job(session)
    total_fetched = sum(r.get("new_articles", 0) for r in fetch_results.values())
    logger.info(
        "Fetch complete: %d new articles across %d sources", total_fetched, len(fetch_results)
    )

    # Step 2: Load ungrouped articles
    articles = session.exec(select(Article).where(Article.story_group_id == None)).all()  # noqa: E711
    if not articles:
        logger.info("No ungrouped articles; pipeline complete.")
        return {"fetched": total_fetched, "stories_created": 0}

    # Step 3: Group by title similarity + persist group IDs before AI calls
    groups = group_articles(list(articles))
    for group_id, group_articles_list in groups.items():
        for article in group_articles_list:
            article.story_group_id = group_id
            session.add(article)
    session.commit()
    logger.info("Grouped %d articles into %d groups", len(articles), len(groups))

    # Step 4: Build sources map for ranker
    sources_list = session.exec(select(NewsSource)).all()
    sources_map = {s.id: s for s in sources_list}

    # Step 5: Rank groups and take top N
    ranked = [
        (score_group(group_articles_list, sources_map), gid, group_articles_list)
        for gid, group_articles_list in groups.items()
    ]
    ranked.sort(key=lambda x: x[0], reverse=True)
    top_groups = ranked[: settings.max_top_stories]
    logger.info("Processing top %d of %d groups", len(top_groups), len(ranked))

    # Create a Briefing shell so we can attach CarouselDrafts to it
    briefing = Briefing(run_at=datetime.now(UTC), status="draft")
    session.add(briefing)
    session.flush()

    # Steps 6–10: Per-group summarize, bias check, persist Story + CarouselDraft
    story_ids = []
    for rank_score, group_id, group_articles_list in top_groups:
        try:
            story_id = _process_group(
                session=session,
                briefing_id=briefing.id,
                group_articles=group_articles_list,
                sources_map=sources_map,
                rank_score=rank_score,
            )
            if story_id is not None:
                story_ids.append(story_id)
        except Exception:
            logger.exception("Failed processing group %d; skipping", group_id)

    briefing.story_ids_json = json.dumps(story_ids)
    session.add(briefing)
    session.commit()
    logger.info("Pipeline complete: briefing_id=%d, stories=%d", briefing.id, len(story_ids))

    return {
        "fetched": total_fetched,
        "groups_found": len(groups),
        "stories_created": len(story_ids),
        "briefing_id": briefing.id,
    }


def _process_group(
    session: Session,
    briefing_id: int,
    group_articles: list,
    sources_map: dict,
    rank_score: float,
) -> int | None:
    """Summarize one story group and persist Story + CarouselDraft."""
    category = group_articles[0].category

    articles_text = "\n\n".join(
        f"Headline: {a.title}\nContent: {a.content or ''}" for a in group_articles
    )

    # Step 6: AI summary
    summary_dict = summarize_story(articles_text, category)

    # Step 7: Bias check
    check_text = f"{summary_dict.get('neutral_headline', '')}\n{summary_dict.get('summary', '')}"
    bias_result = check_bias(check_text)
    if not bias_result.get("clean", True) and bias_result.get("issues"):
        existing = summary_dict.get("bias_warning") or ""
        merged = "; ".join(bias_result["issues"])
        summary_dict["bias_warning"] = (existing + "; " + merged).lstrip("; ")

    sources_json = json.dumps([
        {"name": sources_map[a.source_id].name, "url": a.url}
        for a in group_articles
        if a.source_id in sources_map
    ])

    key_facts = summary_dict.get("key_facts", [])

    # Step 8: Persist Story
    story = Story(
        category=category,
        rank_score=rank_score,
        neutral_headline=summary_dict.get("neutral_headline", ""),
        summary=summary_dict.get("summary", ""),
        why_it_matters=summary_dict.get("why_it_matters", ""),
        key_facts=json.dumps(key_facts if isinstance(key_facts, list) else []),
        sources_json=sources_json,
        confidence_level=float(summary_dict.get("confidence_level", 0.0)),
        bias_warning=summary_dict.get("bias_warning"),
        sensitive_topic=bool(summary_dict.get("sensitive_topic", False)),
    )
    session.add(story)
    session.flush()

    # Steps 9–10: Build carousel + persist CarouselDraft
    story_dict = {
        "neutral_headline": story.neutral_headline,
        "summary": story.summary,
        "key_facts": story.key_facts,
        "sources_json": story.sources_json,
    }
    carousel_content = build_carousel_content(story_dict)

    cover = carousel_content["slides"][0]["text"] if carousel_content["slides"] else ""
    draft = CarouselDraft(
        briefing_id=briefing_id,
        story_id=story.id,
        cover_slide=cover,
        slides_json=json.dumps(carousel_content["slides"]),
        caption=carousel_content["caption"],
        hashtags=carousel_content["hashtags"],
    )
    session.add(draft)

    return story.id
