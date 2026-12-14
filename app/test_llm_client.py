import os
import pytest
import llm_client
from unittest.mock import MagicMock
from llm_client import generate_ai_review


def test_missing_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    result = generate_ai_review("Test prompt")

    assert "API key is not set" in result


import llm_client


def test_rate_limit_error(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    class FakeRateLimitError(Exception):
        pass

    class FakeResponses:
        def create(self, model, input, **kwargs):
            raise FakeRateLimitError()

    class FakeOpenAI:
        def __init__(self):
            self.responses = FakeResponses()

    monkeypatch.setattr(llm_client, "RateLimitError", FakeRateLimitError)
    monkeypatch.setattr(llm_client, "OpenAI", FakeOpenAI)

    result = llm_client.generate_ai_review("Test prompt")

    assert "rate limit or quota was reached" in result

def test_api_connection_error(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    class FakeConnectionError(Exception):
        pass

    class FakeResponses:
        def create(self, model, input, **kwargs):
            raise FakeConnectionError()

    class FakeOpenAI:
        def __init__(self):
            self.responses = FakeResponses()

    monkeypatch.setattr(
        llm_client,
        "APIConnectionError",
        FakeConnectionError
    )

    monkeypatch.setattr(
        llm_client,
        "OpenAI",
        FakeOpenAI
    )

    result = llm_client.generate_ai_review("Test prompt")

    assert "could not connect to the OpenAI API" in result

@pytest.mark.parametrize(
    "review_type, expected_schema, expected_name",
    [
        ("standard", llm_client.REVIEW_SCHEMA, "ismail_review"),
        ("job_match", llm_client.JOB_MATCH_SCHEMA, "ismail_job_match")
    ]
)
def test_schema_selection(
    monkeypatch, review_type, expected_schema, expected_name
):
    """Verify that the correct JSON schema is selected."""

    # Simulate an API key.
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    # Create a simulated OpenAI client.
    mock_client = MagicMock()
    mock_client.responses.create.return_value.output_text = "{}"

    monkeypatch.setattr(llm_client, "OpenAI", lambda: mock_client)

    # Generate a review using the specified review type.
    llm_client.generate_ai_review(
        "Sample prompt",
        review_type=review_type
    )

    # Retrieve the arguments passed to the API.
    arguments = mock_client.responses.create.call_args.kwargs
    response_format = arguments["text"]["format"]

    # Verify the selected schema.
    assert response_format["schema"] == expected_schema
    assert response_format["name"] == expected_name
    assert response_format["strict"] is True

def test_unsupported_review_type():
    """Verify that unsupported review types are rejected."""

    with pytest.raises(ValueError, match="Unsupported review type"):
        llm_client.generate_ai_review(
            "Sample prompt",
            review_type="invalid"
        )