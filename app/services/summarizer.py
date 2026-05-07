"""Generates neutral AI summaries using Claude via the Anthropic SDK."""
import json
import re

import anthropic

from app.config import settings

_client = None

def get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    return _client

SYSTEM_PROMPT = """You are a neutral news summarizer. Your job is to summarize news stories
accurately using only the provided source text. Never invent facts, sources, quotes, dates, or
statistics. Use attribution phrases like "reported by" when appropriate. Keep language factual
and concise. If information is uncertain, say so clearly."""

def _parse_json_response(text: str) -> dict:
    text = text.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if fence_match:
        text = fence_match.group(1).strip()
    return json.loads(text)

def summarize_story(articles_text: str, category: str) -> dict:
    prompt = f"""Summarize the following news articles about a {category} story.

Articles:
{articles_text}

Respond with a JSON object containing:
- neutral_headline (string)
- summary (2-3 sentences, neutral)
- why_it_matters (1-2 sentences)
- key_facts (list of 3-5 bullet strings)
- confidence_level (float 0.0-1.0)
- bias_warning (string or null)
- sensitive_topic (boolean)
"""
    response = get_client().messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )
    return _parse_json_response(response.content[0].text)
