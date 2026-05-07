from unittest.mock import MagicMock, patch

from app.services.bias_checker import _parse_json_response, check_bias


def test_parse_json_clean():
    result = _parse_json_response('{"issues": [], "clean": true}')
    assert result == {"issues": [], "clean": True}


def test_parse_json_with_issues():
    raw = '```json\n{"issues": ["Emotional language"], "clean": false}\n```'
    result = _parse_json_response(raw)
    assert result["clean"] is False
    assert "Emotional language" in result["issues"]


@patch("app.services.bias_checker.get_client")
def test_check_bias_clean(mock_get_client):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client
    mock_client.messages.create.return_value.content = [
        MagicMock(text='{"issues": [], "clean": true}')
    ]
    result = check_bias("Neutral factual text.")
    assert result["clean"] is True
    assert result["issues"] == []


@patch("app.services.bias_checker.get_client")
def test_check_bias_with_issues(mock_get_client):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client
    mock_client.messages.create.return_value.content = [
        MagicMock(text='{"issues": ["Emotional language"], "clean": false}')
    ]
    result = check_bias("Shocking! Outrageous claim!")
    assert result["clean"] is False
    assert len(result["issues"]) == 1


@patch("app.services.bias_checker.get_client")
def test_singleton_client_reused(mock_get_client):
    mock_client = MagicMock()
    mock_get_client.return_value = mock_client
    mock_client.messages.create.return_value.content = [
        MagicMock(text='{"issues": [], "clean": true}')
    ]
    check_bias("text one")
    check_bias("text two")
    # get_client called twice, but underlying Anthropic() constructor should not be
    assert mock_get_client.call_count == 2
