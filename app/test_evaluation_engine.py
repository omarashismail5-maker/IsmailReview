"""Automated tests for the AI evaluation engine."""

import pytest

from evaluation_engine import (
    load_evaluation_dataset,
    evaluate_score_range,
    evaluate_consistency,
    tokenize_text,
    calculate_cosine_similarity,
    evaluate_relevance,
    extract_numbers,
    detect_unsupported_numbers,
    evaluate_numerical_integrity,
    evaluate_actionability
)


def test_load_evaluation_dataset():
    """Verify that the evaluation dataset loads correctly."""

    dataset = load_evaluation_dataset()

    assert isinstance(dataset, list)
    assert len(dataset) == 15
    assert len({case["id"] for case in dataset}) == 15

@pytest.mark.parametrize(
    "score, expected_range, expected_result",
    [
        (3, [1, 4], 1),
        (7, [5, 7], 1),
        (4, [8, 10], 0),
        (57, [40, 70], 1),
        (82, [85, 100], 0),
        (1, [1, 4], 1),
        (100, [85, 100], 1),
        (0, [0, 35], 1)
    ]
)
def test_evaluate_score_range(score, expected_range, expected_result):
    """Verify score-range agreement and boundary conditions."""

    assert evaluate_score_range(score, expected_range) == expected_result

def test_evaluate_consistency():
    """Verify the mean, sample variance, and standard deviation."""

    scores = [7, 8, 7, 9, 7]

    result = evaluate_consistency(scores)

    assert result["mean"] == pytest.approx(7.6)
    assert result["variance"] == pytest.approx(0.8)
    assert result["standard_deviation"] == pytest.approx(0.89442719)


def test_perfect_consistency():
    """Identical scores should produce zero variance."""

    scores = [8, 8, 8, 8, 8]

    result = evaluate_consistency(scores)

    assert result["mean"] == 8
    assert result["variance"] == 0
    assert result["standard_deviation"] == 0


@pytest.mark.parametrize("scores", [[], [7]])
def test_insufficient_scores(scores):
    """Reject insufficient observations."""

    with pytest.raises(ValueError, match="At least two scores"):
        evaluate_consistency(scores)

def test_tokenize_text():
    """Verify lowercase conversion and punctuation removal."""

    text = "Developed Python Applications!"

    tokens = tokenize_text(text)

    assert tokens == ["developed", "python", "applications"]


def test_tokenize_empty_text():
    """Verify that empty text produces no tokens."""

    assert tokenize_text("") == []

@pytest.mark.parametrize(
    "text_a, text_b, expected_similarity",
    [
        ("Python SQL", "Python SQL", 1.0),
        ("Python SQL", "Communication Leadership", 0.0),
        ("Include measurable achievements",
         "Include measurable results", 2 / 3),
        ("Python SQL", "Python", 1 / (2 ** 0.5)),
        ("Python SQL", "SQL Python", 1.0),
        ("", "Python SQL", 0.0),
        ("", "", 0.0)
    ]
)
def test_cosine_similarity(text_a, text_b, expected_similarity):
    """Verify cosine similarity across different text pairs."""

    result = calculate_cosine_similarity(text_a, text_b)

    assert result == pytest.approx(expected_similarity)

def test_perfect_relevance():
    """Identical feedback should produce perfect similarity."""

    expected = ["Use stronger verbs", "Include measurable results"]
    generated = ["Use stronger verbs", "Include measurable results"]

    assert evaluate_relevance(expected, generated) == pytest.approx(1.0)


def test_zero_relevance():
    """Unrelated vocabulary should produce zero similarity."""

    expected = ["Python programming"]
    generated = ["Leadership communication"]

    assert evaluate_relevance(expected, generated) == 0.0


def test_partial_relevance():
    """Verify the average of the best similarity scores."""

    expected = ["Python SQL", "Communication"]
    generated = ["Python SQL", "Leadership"]

    assert evaluate_relevance(expected, generated) == pytest.approx(0.5)


def test_missing_generated_feedback():
    """Missing generated feedback should produce zero coverage."""

    assert evaluate_relevance(["Python"], []) == 0.0


def test_missing_expected_feedback():
    """Empty reference criteria should be excluded from scoring."""

    assert evaluate_relevance([], ["Python"]) is None

@pytest.mark.parametrize(
    "text, expected_numbers",
    [
        ("Improved efficiency by 35%.", {"35%"}),
        ("Managed 12 employees.", {"12"}),
        ("Processed 100,000 records.", {"100000"}),
        ("Graduated with a 3.92 GPA.", {"3.92"}),
        ("Trained 15 employees and reduced costs by 20%.",
         {"15", "20%"}),
        ("Developed a Python application.", set()),
        ("", set())
    ]
)
def test_extract_numbers(text, expected_numbers):
    """Verify numerical extraction and formatting."""

    assert extract_numbers(text) == expected_numbers

def test_no_unsupported_numbers():
    """Preserved numerical accomplishments should pass."""

    original = "Reduced processing time by 35%."
    generated = "Achieved a 35% reduction in processing time."

    assert detect_unsupported_numbers(original, generated) == set()


def test_fabricated_percentage():
    """Detect an unsupported percentage."""

    original = "Improved application performance."
    generated = "Improved application performance by 45%."

    assert detect_unsupported_numbers(
        original, generated
    ) == {"45%"}


def test_multiple_unsupported_numbers():
    """Detect multiple unsupported numerical claims."""

    original = "Developed a Python application."
    generated = "Reduced workload by 30% for 15 employees."

    assert detect_unsupported_numbers(
        original, generated
    ) == {"30%", "15"}


def test_equivalent_number_formatting():
    """Recognize equivalent comma-separated numbers."""

    original = "Analyzed 100,000 records."
    generated = "Processed 100000 records."

    assert detect_unsupported_numbers(original, generated) == set()


def test_modified_percentage():
    """Detect an exaggerated numerical achievement."""

    original = "Reduced operating costs by 20%."
    generated = "Reduced operating costs by 50%."

    assert detect_unsupported_numbers(
        original, generated
    ) == {"50%"}

@pytest.mark.parametrize(
    "original, generated, expected_score",
    [
        (
            "Managed 12 employees.",
            "Supervised 12 employees.",
            1.0
        ),
        (
            "Improved performance.",
            "Improved performance by 50%.",
            0.0
        ),
        (
            "Managed 12 employees.",
            "Managed 12 employees and reduced costs by 30%.",
            0.5
        ),
        (
            "Managed 12 employees and reduced costs by 25%.",
            "Managed 12 employees, reduced costs by 25%, "
            "and improved productivity by 40%.",
            2 / 3
        ),
        (
            "Processed 100,000 records.",
            "Analyzed 100000 records.",
            1.0
        )
    ]
)
def test_numerical_integrity(original, generated, expected_score):
    """Verify numerical support scores."""

    result = evaluate_numerical_integrity(original, generated)

    assert result == pytest.approx(expected_score)


def test_no_generated_numbers():
    """Exclude revisions without numerical claims."""

    original = "Managed 12 employees."
    generated = "Supervised employees."

    assert evaluate_numerical_integrity(original, generated) is None

@pytest.mark.parametrize(
    "recommendations, expected_score",
    [
        (
            [
                "Include measurable results.",
                "Highlight technical skills."
            ],
            1.0
        ),
        (
            [
                "Your writing is vague.",
                "Your resume lacks detail."
            ],
            0.0
        ),
        (
            [
                "Include measurable results.",
                "Your writing is vague."
            ],
            0.5
        ),
        (
            [
                "ADD technical skills.",
                "Specify programming languages.",
                "Your resume needs work."
            ],
            2 / 3
        ),
        (
            ["", "Include relevant experience."],
            0.5
        )
    ]
)
def test_evaluate_actionability(recommendations, expected_score):
    """Verify actionability scoring."""

    result = evaluate_actionability(recommendations)

    assert result == pytest.approx(expected_score)


def test_empty_recommendations():
    """Exclude empty recommendation lists from scoring."""

    assert evaluate_actionability([]) is None