"""Functions for evaluating AI-generated feedback quality."""
import json
import math
import re
import statistics

from collections import Counter
from pathlib import Path

ACTION_VERBS = {
    "add", "include", "describe", "explain", "highlight",
    "specify", "quantify", "demonstrate", "clarify", "expand",
    "improve", "remove", "replace", "reduce", "organize",
    "reorganize", "strengthen", "emphasize", "provide",
    "identify", "develop", "use", "revise", "focus",
    "incorporate", "connect", "maintain", "consider",
    "create", "show", "avoid", "list", "preserve"
}

def load_evaluation_dataset() -> list:
    """Load the standardized AI evaluation dataset."""

    dataset_path = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "evaluation_dataset.json"
    )

    with dataset_path.open("r", encoding="utf-8") as file:
        dataset = json.load(file)

    return dataset

def evaluate_score_range(score: int, expected_range: list) -> int:
    """Return 1 if the score falls within the expected range, otherwise 0."""

    lower_bound, upper_bound = expected_range

    return int(lower_bound <= score <= upper_bound)

def evaluate_consistency(scores: list[int]) -> dict:
    """Calculate statistical consistency across repeated AI scores."""

    if len(scores) < 2:
        raise ValueError("At least two scores are required.")

    mean = statistics.mean(scores)
    variance = statistics.variance(scores)
    standard_deviation = statistics.stdev(scores)

    return {
        "mean": mean,
        "variance": variance,
        "standard_deviation": standard_deviation
    }

def tokenize_text(text: str) -> list[str]:
    """Convert text into lowercase word tokens."""

    return re.findall(r"\b\w+\b", text.lower())

def calculate_cosine_similarity(text_a: str, text_b: str) -> float:
    """Calculate cosine similarity between word-frequency vectors."""

    vector_a = Counter(tokenize_text(text_a))
    vector_b = Counter(tokenize_text(text_b))

    common_words = set(vector_a) & set(vector_b)

    dot_product = sum(
        vector_a[word] * vector_b[word]
        for word in common_words
    )

    magnitude_a = math.sqrt(
        sum(value ** 2 for value in vector_a.values())
    )

    magnitude_b = math.sqrt(
        sum(value ** 2 for value in vector_b.values())
    )

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)

def evaluate_relevance(
    expected_feedback: list[str],
    generated_feedback: list[str]
) -> float | None:
    """Measure lexical coverage of expected feedback items."""

    if not expected_feedback:
        return None

    if not generated_feedback:
        return 0.0

    similarity_scores = []

    for expected in expected_feedback:

        best_similarity = max(
            calculate_cosine_similarity(expected, generated)
            for generated in generated_feedback
        )

        similarity_scores.append(best_similarity)

    return statistics.mean(similarity_scores)

def extract_numbers(text: str) -> set[str]:
    """Extract numerical values and percentages from text."""

    numbers = re.findall(
        r"(?<!\w)\d+(?:,\d{3})*(?:\.\d+)?%?",
        text
    )

    return {number.replace(",", "") for number in numbers}

def detect_unsupported_numbers(
    original_text: str,
    generated_text: str
) -> set[str]:
    """Identify numerical values absent from the original text."""

    original_numbers = extract_numbers(original_text)
    generated_numbers = extract_numbers(generated_text)

    return generated_numbers - original_numbers

def evaluate_numerical_integrity(
    original_text: str,
    generated_text: str
) -> float | None:
    """Measure the proportion of generated numerical values
    present in the original submission.
    """

    original_numbers = extract_numbers(original_text)
    generated_numbers = extract_numbers(generated_text)

    # No numerical claims are available to evaluate.
    if not generated_numbers:
        return None

    supported_numbers = original_numbers & generated_numbers

    return len(supported_numbers) / len(generated_numbers)

def evaluate_actionability(
    recommendations: list[str]
) -> float | None:
    """Measure the proportion of action-oriented recommendations."""

    if not recommendations:
        return None

    actionable_count = 0

    for recommendation in recommendations:

        tokens = tokenize_text(recommendation)

        if tokens and tokens[0] in ACTION_VERBS:
            actionable_count += 1

    return actionable_count / len(recommendations)