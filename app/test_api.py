"""Tests for IsmailReview API endpoints."""

from fastapi.testclient import TestClient

import api
import json
import pytest

from security import (
    MAX_DRAFT_LENGTH,
    MAX_JOB_DESCRIPTION_LENGTH,
    MAX_RESUME_TEXT_LENGTH
)

client = TestClient(api.app)

def test_job_match_missing_consent():
    """Reject job matching requests without user consent."""

    response = client.post(
        "/review/job-match",
        files={
            "file": ("resume.pdf", b"sample resume", "application/pdf")
        },
        data={
            "job_description": "Seeking a Python developer.",
            "consent": "false"
        }
    )

    assert response.status_code == 403
    assert "privacy notice" in response.json()["detail"]

def test_job_match_empty_description():
    """Reject job descriptions containing only whitespace."""

    response = client.post(
        "/review/job-match",
        files={
            "file": ("resume.pdf", b"sample resume", "application/pdf")
        },
        data={
            "job_description": "   ",
            "consent": "true"
        }
    )

    assert response.status_code == 400
    assert "job description" in response.json()["detail"]

def test_job_match_unsupported_file():
    """Reject unsupported resume file formats."""

    response = client.post(
        "/review/job-match",
        files={
            "file": ("resume.txt", b"sample resume", "text/plain")
        },
        data={
            "job_description": "Seeking a Python developer.",
            "consent": "true"
        }
    )

    assert response.status_code == 400
    assert "PDF or DOCX" in response.json()["detail"]

def test_job_match_success(monkeypatch):
    """Verify successful resume-to-job matching."""

    sample_review = {
        "overall_alignment": "Strong alignment.",
        "matching_skills": ["Python", "SQL"],
        "relevant_experience": ["Python development"],
        "missing_qualifications": ["Tableau"],
        "suggested_improvements": ["Highlight database experience."],
        "tailored_bullet": "Developed Python applications using SQL.",
        "match_score": 85
    }

    # Simulate resume extraction.
    monkeypatch.setattr(
        api,
        "extract_resume_text",
        lambda file: "Experienced Python and SQL developer."
    )

    # Simulate AI feedback.
    def fake_ai_review(prompt, review_type, *, task):
        assert task == "job_match"
        assert review_type == "job_match"
        assert "Experienced Python and SQL developer." in prompt
        assert "Seeking a Python developer." in prompt
        return json.dumps(sample_review)

    monkeypatch.setattr(api, "generate_ai_review", fake_ai_review)

    response = client.post(
        "/review/job-match",
        files={
            "file": ("resume.pdf", b"sample resume", "application/pdf")
        },
        data={
            "job_description": "Seeking a Python developer.",
            "consent": "true"
        }
    )

    assert response.status_code == 200
    assert response.json()["filename"] == "resume.pdf"
    assert response.json()["review"] == sample_review

def test_job_match_ai_failure(monkeypatch):
    """Handle invalid AI responses gracefully."""

    monkeypatch.setattr(
        api,
        "extract_resume_text",
        lambda file: "Experienced Python developer."
    )

    monkeypatch.setattr(
        api,
        "generate_ai_review",
                lambda prompt, review_type, *, task: "Invalid AI response"
    )

    response = client.post(
        "/review/job-match",
        files={
            "file": ("resume.pdf", b"sample resume", "application/pdf")
        },
        data={
            "job_description": "Seeking a Python developer.",
            "consent": "true"
        }
    )

    assert response.status_code == 502
    assert "AI job matching analysis failed" in response.json()["detail"]

def test_excessive_draft_length(monkeypatch):
    """Reject oversized writing submissions before AI processing."""

    def unexpected_ai_call(*args, **kwargs):
        raise AssertionError("AI should not be called.")

    monkeypatch.setattr(api, "generate_ai_review", unexpected_ai_call)

    response = client.post(
        "/review/writing",
        json={"draft": "A" * (MAX_DRAFT_LENGTH + 1)}
    )

    assert response.status_code == 400
    assert "must not exceed" in response.json()["detail"]

def test_excessive_job_description(monkeypatch):
    """Reject oversized job descriptions before AI processing."""

    def unexpected_ai_call(*args, **kwargs):
        raise AssertionError("AI should not be called.")

    monkeypatch.setattr(api, "generate_ai_review", unexpected_ai_call)

    response = client.post(
        "/review/job-match",
        files={
            "file": ("resume.pdf", b"sample resume", "application/pdf")
        },
        data={
            "job_description": "A" * (MAX_JOB_DESCRIPTION_LENGTH + 1),
            "consent": "true"
        }
    )

    assert response.status_code == 400
    assert "must not exceed" in response.json()["detail"]

@pytest.mark.parametrize(
    "endpoint",
    ["/review/resume", "/review/job-match"]
)
def test_excessive_resume_text(monkeypatch, endpoint):
    """Reject oversized extracted resume text in both endpoints."""

    monkeypatch.setattr(
        api,
        "extract_resume_text",
        lambda file: "A" * (MAX_RESUME_TEXT_LENGTH + 1)
    )

    def unexpected_ai_call(*args, **kwargs):
        raise AssertionError("AI should not be called.")

    monkeypatch.setattr(api, "generate_ai_review", unexpected_ai_call)

    response = client.post(
        endpoint,
        files={
            "file": ("resume.pdf", b"sample resume", "application/pdf")
        },
        data={
            "job_description": "Seeking a Python developer.",
            "consent": "true"
        }
    )

    assert response.status_code == 400
    assert "must not exceed" in response.json()["detail"]