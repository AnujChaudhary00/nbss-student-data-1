from unittest.mock import MagicMock, patch

from app.services.summarizer import _parse_json_response, summarize_story


def test_parse_json_no_fence():
    raw = '{"neutral_headline": "Test", "summary": "A summary."}'
    result = _parse_json_response(raw)
    assert result["neutral_headline"] == "Test"


def test_parse_json_with_fence():
    raw = '```json\n{"neutral_headline": "Test"}\n```'
    result = _parse_json_response(raw)
    assert result["neutral_headline"] == "Test"


def test_parse_json_multiple_fences():
    # Only the first fenced block should be parsed; trailing fences ignored
    raw = '```json\n{"key": "value"}\n```\nsome trailing text\n```\nignored\n```'
    result = _parse_json_response(raw)
    assert result["key"] == "value"


def test_parse_json_no_json_prefix():
    raw = "```\n{\"x\": 1}\n```"
    result = _parse_json_response(raw)
    assert result["x"] == 1


@patch("app.services.summarizer.get_client")
def test_summarize_story_returns_dict(mock_get_client):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client
    mock_client.messages.create.return_value.content = [
        MagicMock(
            text='{"neutral_headline":"H","summary":"S","why_it_matters":"W",'
                 '"key_facts":["f1"],"confidence_level":0.9,'
                 '"bias_warning":null,"sensitive_topic":false}'
        )
    ]
    result = summarize_story("Article text", "world")
    assert result["neutral_headline"] == "H"
    assert result["confidence_level"] == 0.9
    assert result["sensitive_topic"] is False
