"""Automated tests for the AI benchmarking pipeline."""

import json
import pytest
import benchmark

from benchmark import (
    build_evaluation_prompt,
    generate_evaluation_response,
    evaluate_response,
    benchmark_case,
    average_metric,
    aggregate_results,
    run_benchmark,
    save_benchmark_report
)


@pytest.mark.parametrize(
    "category, expected_type",
    [
        ("Resume bullet", "standard"),
        ("Activity description", "standard"),
        ("Short answer", "standard"),
        ("Essay paragraph", "standard"),
        ("Full resume", "standard"),
        ("Job matching", "job_match")
    ]
)

def test_build_evaluation_prompt(category, expected_type):
    """Verify prompt selection across all evaluation categories."""

    case = {
        "category": category,
        "input": "Sample candidate experience.",
        "job_description": "Seeking a Python developer."
    }

    prompt, review_type, task = build_evaluation_prompt(case)

    expected_task = {
        "Full resume": "resume",
        "Job matching": "job_match"
    }.get(category, "writing")

    assert task == expected_task

    assert case["input"] in prompt
    assert review_type == expected_type

    if category == "Job matching":
        assert case["job_description"] in prompt


def test_unsupported_evaluation_category():
    """Reject unsupported evaluation categories."""

    case = {
        "category": "Invalid category",
        "input": "Sample input."
    }

    with pytest.raises(ValueError, match="Unsupported evaluation category"):
        build_evaluation_prompt(case)
    
@pytest.mark.parametrize(
    "category, score_key, score",
    [
        ("Resume bullet", "score", 8),
        ("Full resume", "score", 7),
        ("Job matching", "match_score", 85)
    ]
)

def test_valid_evaluation_response(
    monkeypatch, category, score_key, score
):
    """Verify that valid AI scores are accepted."""

    case = {
        "category": category,
        "input": "Sample candidate experience.",
        "job_description": "Seeking a Python developer."
    }

    mock_response = {score_key: score}

    monkeypatch.setattr(
        benchmark,
        "generate_ai_review",
        lambda prompt, review_type, **kwargs: json.dumps(mock_response)
    )

    result = generate_evaluation_response(case)

    assert result == mock_response

@pytest.mark.parametrize(
    "category, mock_response, expected_error",
    [
        (
            "Resume bullet",
            {"score": 11},
            "outside the permitted range"
        ),
        (
            "Resume bullet",
            {"score": 0},
            "outside the permitted range"
        ),
        (
            "Job matching",
            {"match_score": 101},
            "outside the permitted range"
        ),
        (
            "Job matching",
            {"match_score": -1},
            "outside the permitted range"
        ),
        (
            "Full resume",
            {"score": "8"},
            "invalid score"
        ),
        (
            "Full resume",
            {"score": True},
            "invalid score"
        ),
        (
            "Full resume",
            {},
            "invalid score"
        )
    ]
)

def test_invalid_evaluation_scores(
    monkeypatch, category, mock_response, expected_error
):
    """Verify that invalid AI scores are rejected."""

    case = {
        "category": category,
        "input": "Sample candidate experience.",
        "job_description": "Seeking a Python developer."
    }

    monkeypatch.setattr(
        benchmark,
        "generate_ai_review",
        lambda prompt, review_type, **kwargs: json.dumps(mock_response)
    )

    with pytest.raises(ValueError, match=expected_error):
        generate_evaluation_response(case)

@pytest.mark.parametrize(
    "mock_response, expected_error",
    [
        ("Invalid JSON", "Invalid AI response"),
        ("", "Invalid AI response"),
        (None, "Invalid AI response"),
        ("[]", "must be a dictionary"),
        ("null", "must be a dictionary")
    ]
)

def test_invalid_evaluation_response(
    monkeypatch, mock_response, expected_error
):
    """Reject malformed or incorrectly structured AI responses."""

    case = {
        "category": "Resume bullet",
        "input": "Sample candidate experience."
    }

    monkeypatch.setattr(
        benchmark,
        "generate_ai_review",
        lambda prompt, review_type, **kwargs: mock_response
    )

    with pytest.raises(ValueError, match=expected_error):
        generate_evaluation_response(case)

def test_evaluate_standard_response():
    """Verify evaluation of a standard writing review."""

    case = {
        "id": "RB001",
        "category": "Resume bullet",
        "input": "Managed 12 employees.",
        "expected_feedback": {
            "strengths": ["Leadership experience"],
            "weaknesses": ["Missing measurable outcomes"],
            "improvements": ["Include measurable results"],
            "score_range": [5, 7]
        }
    }

    review = {
        "score": 6,
        "strengths": ["Leadership experience"],
        "weaknesses": ["Missing measurable outcomes"],
        "suggested_improvements": ["Include measurable results"],
        "improved_version": "Supervised 12 employees."
    }

    result = evaluate_response(case, review)

    assert result["case_id"] == "RB001"
    assert result["score"] == 6
    assert result["score_agreement"] == 1
    assert result["relevance"] == pytest.approx(1.0)
    assert result["numerical_integrity"] == 1.0
    assert result["actionability"] == 1.0

def test_evaluate_job_match_response():
    """Verify evaluation of job matching feedback."""

    case = {
        "id": "JM001",
        "category": "Job matching",
        "input": "Analyzed 500 records using Python.",
        "expected_feedback": {
            "strengths": ["Python programming"],
            "weaknesses": ["Missing SQL experience"],
            "improvements": ["Develop SQL skills"],
            "score_range": [40, 70]
        }
    }

    review = {
        "match_score": 85,
        "matching_skills": ["Python programming"],
        "relevant_experience": ["Data analysis"],
        "missing_qualifications": ["Missing SQL experience"],
        "suggested_improvements": ["Develop SQL skills"],
        "tailored_bullet": "Analyzed 500 records using Python."
    }

    result = evaluate_response(case, review)

    assert result["score"] == 85
    assert result["score_agreement"] == 0
    assert result["relevance"] == pytest.approx(1.0)
    assert result["numerical_integrity"] == 1.0
    assert result["actionability"] == 1.0

def test_evaluate_missing_reference_criteria():
    """Exclude unavailable metrics from evaluation."""

    case = {
        "id": "RB003",
        "category": "Resume bullet",
        "input": "Developed Python applications.",
        "expected_feedback": {
            "strengths": ["Python programming"],
            "weaknesses": [],
            "improvements": [],
            "score_range": [8, 10]
        }
    }

    review = {
        "score": 9,
        "strengths": ["Python programming"],
        "weaknesses": [],
        "suggested_improvements": [],
        "improved_version": "Built Python applications."
    }

    result = evaluate_response(case, review)

    assert result["score_agreement"] == 1
    assert result["relevance"] == pytest.approx(1.0)
    assert result["numerical_integrity"] is None
    assert result["actionability"] is None

def test_benchmark_case_success(monkeypatch):
    """Verify repeated evaluations and consistency calculations."""

    case = {
        "id": "RB001",
        "category": "Resume bullet"
    }

    scores = iter([7, 8, 7])

    monkeypatch.setattr(
        benchmark,
        "generate_evaluation_response",
        lambda case: {"score": next(scores)}
    )

    monkeypatch.setattr(
        benchmark,
        "evaluate_response",
        lambda case, review: {"score": review["score"]}
    )

    result = benchmark_case(case, repetitions=3)

    assert result["attempts"] == 3
    assert result["successful_attempts"] == 3
    assert result["failed_attempts"] == 0
    assert result["consistency"]["mean"] == pytest.approx(22 / 3)
    assert result["consistency"]["variance"] == pytest.approx(1 / 3)
    assert result["consistency"]["standard_deviation"] == pytest.approx(
        (1 / 3) ** 0.5
    )

def test_benchmark_case_partial_failure(monkeypatch):
    """Verify that failed attempts are excluded from statistics."""

    case = {
        "id": "RB001",
        "category": "Resume bullet"
    }

    responses = iter([8, None, 9])

    def fake_response(case):
        score = next(responses)

        if score is None:
            raise ValueError("Invalid AI response.")

        return {"score": score}

    monkeypatch.setattr(
        benchmark,
        "generate_evaluation_response",
        fake_response
    )

    monkeypatch.setattr(
        benchmark,
        "evaluate_response",
        lambda case, review: {"score": review["score"]}
    )

    result = benchmark_case(case, repetitions=3)

    assert result["successful_attempts"] == 2
    assert result["failed_attempts"] == 1
    assert result["errors"][0]["attempt"] == 2
    assert result["consistency"]["mean"] == 8.5

def test_benchmark_case_complete_failure(monkeypatch):
    """Handle cases where every evaluation attempt fails."""

    case = {
        "id": "RB001",
        "category": "Resume bullet"
    }

    def fake_response(case):
        raise ValueError("Invalid AI response.")

    monkeypatch.setattr(
        benchmark,
        "generate_evaluation_response",
        fake_response
    )

    result = benchmark_case(case, repetitions=3)

    assert result["successful_attempts"] == 0
    assert result["failed_attempts"] == 3
    assert result["results"] == []
    assert result["consistency"] is None

@pytest.mark.parametrize("repetitions", [0, 1, -1])
def test_invalid_repetitions(repetitions):
    """Reject insufficient repetition counts."""

    case = {
        "id": "RB001",
        "category": "Resume bullet"
    }

    with pytest.raises(ValueError, match="At least two repetitions"):
        benchmark_case(case, repetitions=repetitions)

@pytest.mark.parametrize(
    "values, expected",
    [
        ([1.0, 0.5, 0.75], 0.75),
        ([1.0, None, 0.5], 0.75),
        ([0.0, 1.0], 0.5),
        ([None, None], None),
        ([], None)
    ]
)

def test_average_metric(values, expected):
    """Verify averaging and exclusion of unavailable metrics."""

    result = average_metric(values)

    if expected is None:
        assert result is None
    else:
        assert result == pytest.approx(expected)

def test_aggregate_results():
    """Verify aggregation of evaluation performance metrics."""

    case_results = [
        {
            "category": "Resume bullet",
            "attempts": 3,
            "successful_attempts": 2,
            "failed_attempts": 1,
            "results": [
                {
                    "score_agreement": 1,
                    "relevance": 0.8,
                    "numerical_integrity": 1.0,
                    "actionability": 0.6
                },
                {
                    "score_agreement": 0,
                    "relevance": 0.6,
                    "numerical_integrity": None,
                    "actionability": 1.0
                }
            ],
            "consistency": {
                "standard_deviation": 0.9
            }
        }
    ]

    report = aggregate_results(case_results)

    assert report["total_cases"] == 1
    assert report["total_attempts"] == 3
    assert report["successful_attempts"] == 2
    assert report["failed_attempts"] == 1
    assert report["success_rate"] == pytest.approx(2 / 3)
    assert report["score_agreement"] == pytest.approx(0.5)
    assert report["average_relevance"] == pytest.approx(0.7)
    assert report["average_numerical_integrity"] == 1.0
    assert report["average_actionability"] == pytest.approx(0.8)
    assert report["average_normalized_std"] == pytest.approx(0.1)

def test_empty_aggregate_results():
    """Handle an empty benchmark without division by zero."""

    report = aggregate_results([])

    assert report["total_cases"] == 0
    assert report["total_attempts"] == 0
    assert report["success_rate"] is None
    assert report["score_agreement"] is None
    assert report["average_relevance"] is None
    assert report["average_numerical_integrity"] is None
    assert report["average_actionability"] is None
    assert report["average_normalized_std"] is None

def test_normalized_standard_deviation():
    """Verify normalization across different scoring scales."""

    case_results = []

    for category, deviation in [
        ("Resume bullet", 0.9),
        ("Job matching", 10.0)
    ]:
        case_results.append({
            "category": category,
            "attempts": 2,
            "successful_attempts": 2,
            "failed_attempts": 0,
            "results": [
                {
                    "score_agreement": 1,
                    "relevance": 0.8,
                    "numerical_integrity": None,
                    "actionability": 1.0
                }
                for _ in range(2)
            ],
            "consistency": {
                "standard_deviation": deviation
            }
        })

    report = aggregate_results(case_results)

    assert report["average_normalized_std"] == pytest.approx(0.1)

def test_run_benchmark(monkeypatch):
    """Verify complete benchmark execution without API requests."""

    dataset = [
        {"id": "RB001", "category": "Resume bullet"},
        {"id": "JM001", "category": "Job matching"}
    ]

    monkeypatch.setattr(
        benchmark,
        "load_evaluation_dataset",
        lambda: dataset
    )

    def fake_benchmark_case(case, repetitions):
        return {
            "case_id": case["id"],
            "category": case["category"],
            "attempts": repetitions,
            "successful_attempts": repetitions,
            "failed_attempts": 0,
            "results": [
                {
                    "score_agreement": 1,
                    "relevance": 0.8,
                    "numerical_integrity": 1.0,
                    "actionability": 0.9
                }
                for _ in range(repetitions)
            ],
            "errors": [],
            "consistency": {
                "standard_deviation": 0.0
            }
        }

    monkeypatch.setattr(
        benchmark,
        "benchmark_case",
        fake_benchmark_case
    )

    report = run_benchmark(repetitions=3)

    assert report["metadata"]["repetitions"] == 3
    assert report["metadata"]["duration_seconds"] >= 0
    assert report["summary"]["total_cases"] == 2
    assert report["summary"]["total_attempts"] == 6
    assert report["summary"]["success_rate"] == 1.0
    assert report["summary"]["average_relevance"] == pytest.approx(0.8)
    assert len(report["case_results"]) == 2

def test_save_benchmark_report(monkeypatch, tmp_path):
    """Verify that benchmark reports are saved correctly."""

    monkeypatch.setattr(
        benchmark,
        "__file__",
        str(tmp_path / "app" / "benchmark.py")
    )

    report = {
        "metadata": {
            "model": "test-model",
            "repetitions": 3
        },
        "summary": {
            "total_cases": 15,
            "success_rate": 1.0
        },
        "case_results": []
    }

    report_path = save_benchmark_report(report)

    assert report_path.exists()
    assert report_path.suffix == ".json"
    assert report_path.parent == (
        tmp_path / "data" / "benchmark_results"
    )

    with report_path.open("r", encoding="utf-8") as file:
        saved_report = json.load(file)

    assert saved_report == report