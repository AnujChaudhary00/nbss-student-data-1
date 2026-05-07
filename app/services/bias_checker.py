"""Checks generated content for bias and sensational language."""
import json
import re

import anthropic

from app.config import settings

_client = None

BIAS_SYSTEM = """You are an editorial bias and sensationalism checker. Evaluate the given text
and flag any: emotional language, clickbait phrasing, political framing, unsupported claims,
missing attribution, defamatory wording, or overconfident language."""


def get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    return _client


def _parse_json_response(text: str) -> dict:
    text = text.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if fence_match:
        text = fence_match.group(1).strip()
    return json.loads(text)


def check_bias(text: str) -> dict:
    response = get_client().messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        system=BIAS_SYSTEM,
        messages=[{
            "role": "user",
            "content": f"Check this text for bias and sensationalism:\n\n{text}\n\n"
                       'Respond with JSON: {"issues": [list of strings], "clean": boolean}',
        }],
    )
    return _parse_json_response(response.content[0].text)
