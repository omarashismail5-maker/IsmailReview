"""Automated security tests for IsmailReview."""

import pytest

from security import (
    validate_text,
    MAX_DRAFT_LENGTH,
    MAX_JOB_DESCRIPTION_LENGTH,
    MAX_RESUME_TEXT_LENGTH,
    redact_sensitive_information,
    validate_ai_output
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

@pytest.mark.parametrize(
    "email",
    [
        "john@example.com",
        "john.smith@example.com",
        "student123@university.edu",
        "john+work@example.org"
    ]
)

def test_email_redaction(email):
    """Verify that email addresses are masked."""

    text = f"Contact me at {email}"

    result = redact_sensitive_information(text)

    assert email not in result
    assert "[EMAIL REDACTED]" in result

@pytest.mark.parametrize(
    "phone",
    [
        "919-555-0123",
        "(919) 555-0123",
        "9195550123",
        "919.555.0123",
        "+1 919-555-0123"
    ]
)

def test_phone_redaction(phone):
    """Verify that common US phone numbers are masked."""

    result = redact_sensitive_information(phone)

    assert result == "[PHONE REDACTED]"

@pytest.mark.parametrize(
    "text",
    [
        "Graduated with a 3.92 GPA.",
        "Reduced operating costs by 35%.",
        "Managed 15 employees.",
        "Analyzed 100,000 customer records.",
        "Employment: June 2025 - August 2026."
    ]
)

def test_preserve_resume_information(text):
    """Preserve legitimate numerical resume information."""

    assert redact_sensitive_information(text) == text

def test_multiple_redactions():
    """Mask contact details while preserving achievements."""

    text = (
        "John Smith\n"
        "john@example.com\n"
        "(919) 555-0123\n"
        "Reduced costs by 28%."
    )

    result = redact_sensitive_information(text)

    assert "john@example.com" not in result
    assert "(919) 555-0123" not in result
    assert "[EMAIL REDACTED]" in result
    assert "[PHONE REDACTED]" in result
    assert "Reduced costs by 28%." in result

@pytest.fixture
def valid_standard_review():
    """Provide a valid sample AI review."""

    return {
        "overall_impression": "Strong submission.",
        "strengths": ["Clear communication."],
        "weaknesses": ["Limited technical detail."],
        "why_it_matters": "Specificity improves clarity.",
        "suggested_improvements": ["Include technical examples."],
        "improved_version": "Developed Python applications.",
        "score": 8
    }

def test_valid_standard_output(valid_standard_review):
    """Accept correctly structured AI feedback."""

    result = validate_ai_output(valid_standard_review)

    assert result == valid_standard_review

@pytest.mark.parametrize(
    "invalid_score",
    [0, 11, -1, 7.5, "8", True, None]
)

def test_invalid_standard_score(
    valid_standard_review,
    invalid_score
):
    """Reject invalid AI-generated scores."""

    valid_standard_review["score"] = invalid_score

    with pytest.raises(ValueError, match="failed output validation"):
        validate_ai_output(valid_standard_review)

def test_missing_output_field(valid_standard_review):
    """Reject responses missing required fields."""

    del valid_standard_review["strengths"]

    with pytest.raises(ValueError, match="failed output validation"):
        validate_ai_output(valid_standard_review)


def test_unexpected_output_field(valid_standard_review):
    """Reject responses containing unexpected fields."""

    valid_standard_review["unexpected_field"] = "Sample value"

    with pytest.raises(ValueError, match="failed output validation"):
        validate_ai_output(valid_standard_review)

@pytest.fixture
def valid_job_match_review():
    """Provide a valid sample job matching response."""

    return {
        "overall_alignment": "Strong alignment.",
        "matching_skills": ["Python", "SQL"],
        "relevant_experience": ["Software development"],
        "missing_qualifications": ["Tableau"],
        "suggested_improvements": ["Highlight database experience."],
        "tailored_bullet": "Developed Python applications using SQL.",
        "match_score": 85
    }

@pytest.mark.parametrize("score", [0, 85, 100])
def test_valid_job_match_output(valid_job_match_review, score):
    """Accept valid job matching scores, including boundaries."""

    valid_job_match_review["match_score"] = score

    result = validate_ai_output(
        valid_job_match_review,
        review_type="job_match"
    )

    assert result == valid_job_match_review

@pytest.mark.parametrize(
    "invalid_score",
    [-1, 101, 85.5, "85", True, None]
)
def test_invalid_job_match_score(
    valid_job_match_review,
    invalid_score
):
    """Reject invalid job matching scores."""

    valid_job_match_review["match_score"] = invalid_score

    with pytest.raises(ValueError, match="failed output validation"):
        validate_ai_output(
            valid_job_match_review,
            review_type="job_match"
        )

@pytest.mark.parametrize(
    "field, invalid_value",
    [
        ("strengths", "Python"),
        ("weaknesses", [123]),
        ("overall_impression", 42),
        ("suggested_improvements", None),
        ("improved_version", True)
    ]
)
def test_invalid_output_field_types(
    valid_standard_review,
    field,
    invalid_value
):
    """Reject incorrectly typed feedback fields."""

    valid_standard_review[field] = invalid_value

    with pytest.raises(ValueError, match="failed output validation"):
        validate_ai_output(valid_standard_review)

def test_unsupported_output_review_type(valid_standard_review):
    """Reject unsupported review types."""

    with pytest.raises(ValueError, match="Unsupported review type"):
        validate_ai_output(
            valid_standard_review,
            review_type="invalid"
        )