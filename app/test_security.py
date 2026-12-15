"""Automated security tests for IsmailReview."""

import pytest

from security import (
    validate_text,
    MAX_DRAFT_LENGTH,
    MAX_JOB_DESCRIPTION_LENGTH,
    MAX_RESUME_TEXT_LENGTH
)

def test_valid_text():
    """Accept valid text submissions."""

    text = "Developed a Python application."

    result = validate_text(text, MAX_DRAFT_LENGTH, "Draft")

    assert result == text


def test_whitespace_removal():
    """Remove unnecessary surrounding whitespace."""

    text = "   Developed a Python application.   "

    result = validate_text(text, MAX_DRAFT_LENGTH, "Draft")

    assert result == "Developed a Python application."

@pytest.mark.parametrize(
    "text",
    ["", "   ", "\n", "\t", " \n\t "]
)
def test_empty_text(text):
    """Reject empty and whitespace-only submissions."""

    with pytest.raises(ValueError, match="cannot be empty"):
        validate_text(text, MAX_DRAFT_LENGTH, "Draft")


@pytest.mark.parametrize(
    "text",
    [None, 123, True, [], {}]
)
def test_invalid_text_type(text):
    """Reject non-string inputs."""

    with pytest.raises(ValueError, match="must be text"):
        validate_text(text, MAX_DRAFT_LENGTH, "Draft")

@pytest.mark.parametrize(
    "limit",
    [
        MAX_DRAFT_LENGTH,
        MAX_JOB_DESCRIPTION_LENGTH,
        MAX_RESUME_TEXT_LENGTH
    ]
)
def test_maximum_allowed_length(limit):
    """Accept submissions exactly at the permitted limit."""

    text = "A" * limit

    assert validate_text(text, limit, "Input") == text


@pytest.mark.parametrize(
    "limit",
    [
        MAX_DRAFT_LENGTH,
        MAX_JOB_DESCRIPTION_LENGTH,
        MAX_RESUME_TEXT_LENGTH
    ]
)
def test_excessive_length(limit):
    """Reject submissions exceeding the permitted limit."""

    text = "A" * (limit + 1)

    with pytest.raises(ValueError, match="must not exceed"):
        validate_text(text, limit, "Input")