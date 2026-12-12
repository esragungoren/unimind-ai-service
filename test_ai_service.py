"""Unit tests for analyze_text. The Gemini client is mocked, so no API key or network is needed.

Run with: python -m pytest -q test_ai_service.py
"""
import json
from unittest.mock import MagicMock, patch

import pytest
from pydantic import ValidationError

from ai_service import analyze_text

VALID_RESPONSE = {
    "summary": "The team decided to use a relational database.",
    "key_points": ["Relational database chosen over NoSQL"],
    "action_items": [
        {"task": "Prepare sample SQL queries", "owner": "Ahmet", "priority": "Not specified"}
    ],
    "decisions": ["Use a relational database instead of NoSQL"],
    "missing_info": ["Deadline for the ER diagram is not stated"],
}


@pytest.fixture(autouse=True)
def api_key(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)


def make_client(payload):
    text = payload if isinstance(payload, str) else json.dumps(payload)
    client = MagicMock()
    client.models.generate_content.return_value = MagicMock(text=text)
    return client


@pytest.mark.parametrize("text", ["", "   ", "\n\t"])
def test_empty_text_raises_value_error_without_calling_api(text):
    with patch("ai_service.genai.Client") as client_cls:
        with pytest.raises(ValueError):
            analyze_text(text)
        client_cls.assert_not_called()


def test_missing_api_key_raises_environment_error(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    with pytest.raises(EnvironmentError):
        analyze_text("Some note")


def test_valid_response_is_returned_as_dict():
    client = make_client(VALID_RESPONSE)
    with patch("ai_service.genai.Client", return_value=client):
        result = analyze_text("Some note")
    assert result == VALID_RESPONSE
    assert isinstance(result, dict)


def test_empty_lists_are_accepted():
    payload = {**VALID_RESPONSE, "action_items": [], "decisions": [], "missing_info": []}
    with patch("ai_service.genai.Client", return_value=make_client(payload)):
        result = analyze_text("Inheritance reduces code duplication.")
    assert result["action_items"] == []
    assert result["decisions"] == []
    assert result["missing_info"] == []


def test_invalid_priority_is_rejected():
    bad = {
        **VALID_RESPONSE,
        "action_items": [{"task": "x", "owner": "Ahmet", "priority": "Urgent"}],
    }
    with patch("ai_service.genai.Client", return_value=make_client(bad)):
        with pytest.raises(ValidationError):
            analyze_text("Some note")


def test_missing_field_is_rejected():
    bad = {k: v for k, v in VALID_RESPONSE.items() if k != "summary"}
    with patch("ai_service.genai.Client", return_value=make_client(bad)):
        with pytest.raises(ValidationError):
            analyze_text("Some note")


def test_malformed_json_is_rejected():
    with patch("ai_service.genai.Client", return_value=make_client("not json {")):
        with pytest.raises(ValidationError):
            analyze_text("Some note")


def test_text_prompt_and_settings_are_sent_to_model():
    client = make_client(VALID_RESPONSE)
    with patch("ai_service.genai.Client", return_value=client):
        analyze_text("My note")
    kwargs = client.models.generate_content.call_args.kwargs
    assert kwargs["contents"] == "My note"
    assert kwargs["config"].temperature == 0.0
    assert kwargs["config"].response_mime_type == "application/json"
    assert "Not specified" in kwargs["config"].system_instruction
