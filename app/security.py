"""Security and input validation utilities for IsmailReview."""

MAX_DRAFT_LENGTH = 10000
MAX_JOB_DESCRIPTION_LENGTH = 20000
MAX_RESUME_TEXT_LENGTH = 50000

def validate_text(
    text: str,
    max_length: int,
    field_name: str
) -> str:
    """Validate text input before AI processing."""

    if not isinstance(text, str):
        raise ValueError(f"{field_name} must be text.")

    if len(text) > max_length:
        raise ValueError(
            f"{field_name} must not exceed {max_length} characters."
        )

    text = text.strip()

    if not text:
        raise ValueError(f"{field_name} cannot be empty.")

    return text