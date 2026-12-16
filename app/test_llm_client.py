import os
import pytest
import llm_client
from unittest.mock import MagicMock
from llm_client import generate_ai_review
from security import SECURITY_INSTRUCTIONS
from review_engine import (
    build_writing_instructions,
    build_resume_instructions,
    build_job_matching_instructions
)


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

@pytest.mark.parametrize(
    "review_type",
    ["standard", "job_match"]
)
def test_security_instructions(monkeypatch, review_type):
    """Verify that every AI request includes security instructions."""

    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    mock_client = MagicMock()
    mock_client.responses.create.return_value.output_text = "{}"

    monkeypatch.setattr(llm_client, "OpenAI", lambda: mock_client)

    prompt = "Sample resume submitted for evaluation."

    llm_client.generate_ai_review(
        prompt,
        review_type=review_type
    )

    arguments = mock_client.responses.create.call_args.kwargs

    assert arguments["instructions"] == SECURITY_INSTRUCTIONS
    assert arguments["input"] == prompt
    assert arguments["text"]["format"]["strict"] is True

def test_user_content_separation(monkeypatch):
    """Verify that submitted content stays outside trusted instructions."""

    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    mock_client = MagicMock()
    mock_client.responses.create.return_value.output_text = "{}"

    monkeypatch.setattr(llm_client, "OpenAI", lambda: mock_client)

    user_content = "UNIQUE_SAMPLE_RESUME_CONTENT_12345"

    llm_client.generate_ai_review(user_content)

    arguments = mock_client.responses.create.call_args.kwargs

    assert user_content in arguments["input"]
    assert user_content not in arguments["instructions"]
    assert arguments["instructions"] == SECURITY_INSTRUCTIONS

@pytest.mark.parametrize(
    "task, expected_instructions",
    [
        ("writing", build_writing_instructions("Resume bullet")),
        ("resume", build_resume_instructions()),
        ("job_match", build_job_matching_instructions())
    ]
)
def test_select_instructions(task, expected_instructions):
    """Verify trusted instructions for each review task."""

    result = llm_client.select_instructions(
        task,
        input_type="Resume bullet"
    )

    assert SECURITY_INSTRUCTIONS in result
    assert expected_instructions in result

def test_unsupported_instruction_task():
    """Reject unrecognized review tasks."""

    with pytest.raises(ValueError, match="Unsupported review task"):
        llm_client.select_instructions("invalid_task")

def test_unknown_writing_category():
    """Ensure unknown writing categories use default guidance."""

    result = llm_client.select_instructions(
        "writing",
        input_type="UNRECOGNIZED_CATEGORY"
    )

    assert "UNRECOGNIZED_CATEGORY" not in result
    assert "Input Type: Unknown" in result
def test_trusted_instruction_separation(monkeypatch):
    """Verify separation of trusted instructions and user content."""

    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    mock_client = MagicMock()
    mock_client.responses.create.return_value.output_text = "{}"

    monkeypatch.setattr(llm_client, "OpenAI", lambda: mock_client)

    user_content = "UNIQUE_RESUME_CONTENT_12345"

    llm_client.generate_ai_review(
        user_content,
        task="resume"
    )

    arguments = mock_client.responses.create.call_args.kwargs

    assert SECURITY_INSTRUCTIONS in arguments["instructions"]
    assert build_resume_instructions() in arguments["instructions"]
    assert user_content == arguments["input"]
    assert user_content not in arguments["instructions"]