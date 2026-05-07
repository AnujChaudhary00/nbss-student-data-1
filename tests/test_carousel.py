import json

from app.services.carousel import build_carousel_content

STORY = {
    "neutral_headline": "Test Headline",
    "summary": "A test summary.",
    "key_facts": json.dumps(["Fact one", "Fact two"]),
    "sources_json": json.dumps([{"name": "Reuters", "url": "https://reuters.com"}]),
}


def test_cover_slide_is_first():
    result = build_carousel_content(STORY)
    assert result["slides"][0]["type"] == "cover"
    assert result["slides"][0]["text"] == "Test Headline"


def test_fact_slides_generated():
    result = build_carousel_content(STORY)
    fact_slides = [s for s in result["slides"] if s["type"] == "fact"]
    assert len(fact_slides) == 2


def test_sources_slide_uses_sources_json():
    result = build_carousel_content(STORY)
    sources_slide = next(s for s in result["slides"] if s["type"] == "sources")
    assert "Reuters" in sources_slide["text"]


def test_sources_slide_not_empty():
    # Regression: old code used "sources" key instead of "sources_json"
    result = build_carousel_content(STORY)
    sources_slide = next(s for s in result["slides"] if s["type"] == "sources")
    assert sources_slide["text"] != "Sources: "


def test_empty_key_facts_no_fact_slides():
    story = {**STORY, "key_facts": "[]"}
    result = build_carousel_content(story)
    fact_slides = [s for s in result["slides"] if s["type"] == "fact"]
    assert len(fact_slides) == 0


def test_caption_is_summary():
    result = build_carousel_content(STORY)
    assert result["caption"] == "A test summary."


def test_hashtags_present():
    result = build_carousel_content(STORY)
    assert result["hashtags"].startswith("#")
