from review_engine import build_review_prompt, build_full_resume_prompt
from review_engine import build_job_matching_prompt
import json
import pytest

from review_engine import build_review_input

# Tests whether build_review_prompt correctly handles a resume bullet.
def test_resume_bullet():
    draft = "Helped fix machines and respond to questions."
    input_type = "Resume bullet"

    prompt = build_review_prompt(draft, input_type)

    assert draft in prompt
    assert input_type in prompt
    assert "strong action verbs" in prompt.lower()
    assert "Overall Impression" in prompt
    assert "Strengths" in prompt
    assert "Weaknesses" in prompt
    assert "Suggested Improvements" in prompt
    assert "Improved Version" in prompt
    assert "Score" in prompt
    

# Tests whether build_review_prompt correctly handles an activity description.
def test_activity_description():
    draft = "Played intramural volleyball."
    input_type = "Activity description"

    prompt = build_review_prompt(draft, input_type)

    assert draft in prompt
    assert input_type in prompt
    assert "leadership or initiative" in prompt.lower()


# Tests whether build_review_prompt correctly handles a short answer.
def test_short_answer():
    draft = "I would like to join this program because it matches my interests."
    input_type = "Short answer"

    prompt = build_review_prompt(draft, input_type)

    assert draft in prompt
    assert input_type in prompt
    assert "clear motivation" in prompt.lower()

# Tests whether build_review_prompt correctly handles an essay paragraph.
def test_essay_paragraph():
    draft = "Rock climbing taught me how to stay calm under pressure, recover from setbacks, and trust the people around me."
    input_type = "Essay paragraph"

    prompt = build_review_prompt(draft, input_type)

    assert draft in prompt
    assert input_type in prompt
    assert "storytelling and reflection" in prompt.lower()


# Tests whether build_review_prompt correctly handles unknown input.
def test_unknown():
    draft = "A bunch of nothing."
    input_type = "Unknown"

    prompt = build_review_prompt(draft, input_type)

    assert draft in prompt
    assert input_type in prompt
    assert "context or information is missing" in prompt.lower()

# Tests to make sure the review prompt stucture is accurate
def test_review_prompt_structure():
    draft = "Sample application writing."
    input_type = "Unknown"

    prompt = build_review_prompt(draft, input_type)

    required_sections = [
        "Overall Impression",
        "Strengths",
        "Weaknesses",
        "Why It Matters",
        "Suggested Improvements",
        "Improved Version",
        "Score"
    ]

    for section in required_sections:
        assert section in prompt

    assert "Preserve the writer's meaning and voice" in prompt

def test_full_resume_prompt():

    # Create a fictional resume.
    resume = """
    Jane Doe
    B.S. Computer Science
    Software Engineering Intern
    Developed Python applications.
    """

    # Generate the full-resume prompt.
    prompt = build_full_resume_prompt(resume)

    # Extract and deserialize the structured resume input.
    content = json.loads(prompt.rsplit("\n\n", 1)[1])

    # Verify that the original resume is preserved.
    assert content["resume"] == resume

    # Verify that the prompt evaluates a complete resume.
    assert "complete document" in prompt.lower()

    # Verify that important feedback categories are included.
    assert "strengths" in prompt
    assert "weaknesses" in prompt
    assert "suggested_improvements" in prompt
    assert "score" in prompt

    # Verify that the model cannot invent qualifications.
    assert "do not invent" in prompt.lower()
    
def test_job_matching_prompt():
    """Verify that the job matching prompt contains both inputs."""

    resume_text = "Developed Python applications using SQL."
    job_description = "Seeking a data analyst with Python and SQL."

    prompt = build_job_matching_prompt(
        resume_text,
        job_description
    )

    assert resume_text in prompt
    assert job_description in prompt
    assert "matching_skills" in prompt
    assert "relevant_experience" in prompt
    assert "missing_qualifications" in prompt
    assert "match_score" in prompt
    assert "tailored_bullet" in prompt

def test_structured_review_input():
    """Verify that multiple documents are serialized correctly."""

    result = build_review_input(
        resume="Python developer.",
        job_description="Seeking a data analyst."
    )

    data = json.loads(result)

    assert data["resume"] == "Python developer."
    assert data["job_description"] == "Seeking a data analyst."


def test_structured_input_special_characters():
    """Verify that special characters are preserved."""

    draft = 'Developed "IsmailReview" using Python.\nTested successfully.'

    result = build_review_input(draft=draft)

    assert json.loads(result)["draft"] == draft


def test_empty_structured_input():
    """Reject missing input fields."""

    with pytest.raises(ValueError, match="cannot be empty"):
        build_review_input()


def test_invalid_structured_input():
    """Reject non-string document content."""

    with pytest.raises(ValueError, match="must be text"):
        build_review_input(draft=123)


def test_blank_structured_input():
    """Reject whitespace-only document content."""

    with pytest.raises(ValueError, match="cannot be empty"):
        build_review_input(draft="   ")