import os

from openai import (
    OpenAI,
    APIConnectionError,
    AuthenticationError,
    RateLimitError,
    APIStatusError,
)

from security import SECURITY_INSTRUCTIONS
from review_engine import (
    build_writing_instructions,
    build_resume_instructions,
    build_job_matching_instructions
)

# Define the structured output for standard writing and resume reviews.
REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "overall_impression": {"type": "string"},
        "strengths": {
            "type": "array",
            "items": {"type": "string"}
        },
        "weaknesses": {
            "type": "array",
            "items": {"type": "string"}
        },
        "why_it_matters": {"type": "string"},
        "suggested_improvements": {
            "type": "array",
            "items": {"type": "string"}
        },
        "improved_version": {"type": "string"},
        "score": {"type": "integer"}
    },
    "required": [
        "overall_impression",
        "strengths",
        "weaknesses",
        "why_it_matters",
        "suggested_improvements",
        "improved_version",
        "score"
    ],
    "additionalProperties": False
}

# Define the structured output for resume-to-job matching.
JOB_MATCH_SCHEMA = {
    "type": "object",
    "properties": {
        "overall_alignment": {"type": "string"},
        "matching_skills": {
            "type": "array",
            "items": {"type": "string"}
        },
        "relevant_experience": {
            "type": "array",
            "items": {"type": "string"}
        },
        "missing_qualifications": {
            "type": "array",
            "items": {"type": "string"}
        },
        "suggested_improvements": {
            "type": "array",
            "items": {"type": "string"}
        },
        "tailored_bullet": {"type": "string"},
        "match_score": {
            "type": "integer",
            "minimum": 0,
            "maximum": 100
        }
    },
    "required": [
        "overall_alignment",
        "matching_skills",
        "relevant_experience",
        "missing_qualifications",
        "suggested_improvements",
        "tailored_bullet",
        "match_score"
    ],
    "additionalProperties": False
}

def select_instructions(
    task: str,
    input_type: str = "Unknown"
) -> str:
    """Select trusted instructions for the requested review task."""

    if task == "writing":
        instructions = build_writing_instructions(input_type)

    elif task == "resume":
        instructions = build_resume_instructions()

    elif task == "job_match":
        instructions = build_job_matching_instructions()

    else:
        raise ValueError("Unsupported review task.")

    return f"{SECURITY_INSTRUCTIONS}\n\n{instructions}"

def generate_ai_review(prompt, review_type="standard", *, task=None, input_type="Unknown"):
    """Generate structured AI feedback based on the review type."""

    instructions = (
        select_instructions(task, input_type)
        if task is not None
        else SECURITY_INSTRUCTIONS
    )

    # Select the appropriate response schema.
    if review_type == "job_match":
        schema = JOB_MATCH_SCHEMA
        schema_name = "ismail_job_match"

    elif review_type == "standard":
        schema = REVIEW_SCHEMA
        schema_name = "ismail_review"

    else:
        raise ValueError("Unsupported review type.")

    if not os.getenv("OPENAI_API_KEY"):
        return (
            "IsmailReview could not connect to the AI service because "
            "the OpenAI API key is not set."
        )

    try:
        client = OpenAI()

        response = client.responses.create(
            model="gpt-5.6",
            instructions=instructions,
            input=prompt,
            text={
                "format": {
                    "type": "json_schema",
                    "name": schema_name,
                    "strict": True,
                    "schema": schema
                }
            }
        )

        return response.output_text

    except AuthenticationError:
        return (
            "IsmailReview could not authenticate with the OpenAI API. "
            "Please check the API key."
        )

    except RateLimitError:
        return (
            "IsmailReview could not generate a review because the "
            "API rate limit or quota was reached."
        )

    except APIConnectionError:
        return (
            "IsmailReview could not connect to the OpenAI API. "
            "Please check your internet connection and try again."
        )

    except APIStatusError as error:
        return (
            f"IsmailReview received an API error "
            f"(status code {error.status_code})."
        )