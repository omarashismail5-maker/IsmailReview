"""Benchmark AI-generated feedback using standardized evaluation cases."""

import json
import statistics
from datetime import datetime, timezone
from pathlib import Path

from evaluation_engine import (
    load_evaluation_dataset,
    evaluate_score_range,
    evaluate_consistency,
    evaluate_relevance,
    evaluate_numerical_integrity,
    evaluate_actionability
)

from review_engine import build_review_input

from llm_client import generate_ai_review

def build_evaluation_prompt(case: dict) -> tuple[str, str, str]:
    """Prepare structured evaluation input and select its review task."""

    category = case["category"]
    user_input = case["input"]

    if category == "Full resume":
        return (
            build_review_input(resume=user_input),
            "standard",
            "resume"
        )

    if category == "Job matching":
        return (
            build_review_input(
                resume=user_input,
                job_description=case["job_description"]
            ),
            "job_match",
            "job_match"
        )

    if category in {
        "Resume bullet",
        "Activity description",
        "Short answer",
        "Essay paragraph"
    }:
        return (
            build_review_input(draft=user_input),
            "standard",
            "writing"
        )

    raise ValueError(f"Unsupported evaluation category: {category}")

def generate_evaluation_response(case: dict) -> dict:
    """Generate and validate AI feedback for an evaluation case."""

    review_input, review_type, task = build_evaluation_prompt(case)

    ai_response = generate_ai_review(
        review_input,
        review_type=review_type,
        task=task,
        input_type=case["category"]
    )

    try:
        review = json.loads(ai_response)

    except (json.JSONDecodeError, TypeError) as error:
        raise ValueError("Invalid AI response.") from error

    if not isinstance(review, dict):
        raise ValueError("AI response must be a dictionary.")

    if review_type == "job_match":
        score_key = "match_score"
        minimum_score = 0
        maximum_score = 100
    else:
        score_key = "score"
        minimum_score = 1
        maximum_score = 10

    score = review.get(score_key)

    if type(score) is not int:
        raise ValueError("AI response contains an invalid score.")

    if not minimum_score <= score <= maximum_score:
        raise ValueError("AI score is outside the permitted range.")

    return review

def evaluate_response(case: dict, review: dict) -> dict:
    """Evaluate an AI-generated response against reference criteria."""

    expected = case["expected_feedback"]
    is_job_match = case["category"] == "Job matching"

    if is_job_match:
        score = review["match_score"]
        strengths = (
            review["matching_skills"]
            + review["relevant_experience"]
        )
        weaknesses = review["missing_qualifications"]
        revision = review["tailored_bullet"]

    else:
        score = review["score"]
        strengths = review["strengths"]
        weaknesses = review["weaknesses"]
        revision = review["improved_version"]

    improvements = review["suggested_improvements"]

    score_agreement = evaluate_score_range(
        score,
        expected["score_range"]
    )

    relevance_scores = [
        evaluate_relevance(expected["strengths"], strengths),
        evaluate_relevance(expected["weaknesses"], weaknesses),
        evaluate_relevance(expected["improvements"], improvements)
    ]

    valid_scores = [
        value for value in relevance_scores
        if value is not None
    ]

    relevance = (
        statistics.mean(valid_scores)
        if valid_scores else None
    )

    numerical_integrity = evaluate_numerical_integrity(
        case["input"],
        revision
    )

    actionability = evaluate_actionability(improvements)

    return {
        "case_id": case["id"],
        "category": case["category"],
        "score": score,
        "score_agreement": score_agreement,
        "relevance": relevance,
        "numerical_integrity": numerical_integrity,
        "actionability": actionability
    }

def benchmark_case(case: dict, repetitions: int = 3) -> dict:
    """Evaluate a single case repeatedly and measure consistency."""

    if repetitions < 2:
        raise ValueError("At least two repetitions are required.")

    results = []
    errors = []

    for attempt in range(repetitions):

        try:
            review = generate_evaluation_response(case)

            evaluation = evaluate_response(case, review)

            results.append(evaluation)

        except (ValueError, KeyError, TypeError) as error:
            errors.append({
                "attempt": attempt + 1,
                "error": str(error)
            })

    scores = [result["score"] for result in results]

    consistency = (
        evaluate_consistency(scores)
        if len(scores) >= 2
        else None
    )

    return {
        "case_id": case["id"],
        "category": case["category"],
        "attempts": repetitions,
        "successful_attempts": len(results),
        "failed_attempts": len(errors),
        "results": results,
        "errors": errors,
        "consistency": consistency
    }

def average_metric(values: list) -> float | None:
    """Calculate the mean while excluding unavailable values."""

    valid_values = [
        value for value in values
        if value is not None
    ]

    return statistics.mean(valid_values) if valid_values else None

def aggregate_results(case_results: list[dict]) -> dict:
    """Aggregate performance metrics across evaluation cases."""

    total_attempts = 0
    successful_attempts = 0
    failed_attempts = 0

    score_agreements = []
    relevance_scores = []
    numerical_scores = []
    actionability_scores = []
    normalized_deviations = []

    for case in case_results:

        total_attempts += case["attempts"]
        successful_attempts += case["successful_attempts"]
        failed_attempts += case["failed_attempts"]

        for result in case["results"]:
            score_agreements.append(result["score_agreement"])
            relevance_scores.append(result["relevance"])
            numerical_scores.append(result["numerical_integrity"])
            actionability_scores.append(result["actionability"])

        if case["consistency"] is not None:

            score_range = (
                100 if case["category"] == "Job matching" else 9
            )

            normalized_deviation = (
                case["consistency"]["standard_deviation"]
                / score_range
            )

            normalized_deviations.append(normalized_deviation)

    return {
        "total_cases": len(case_results),
        "total_attempts": total_attempts,
        "successful_attempts": successful_attempts,
        "failed_attempts": failed_attempts,
        "success_rate": (
            successful_attempts / total_attempts
            if total_attempts else None
        ),
        "score_agreement": average_metric(score_agreements),
        "average_relevance": average_metric(relevance_scores),
        "average_numerical_integrity": average_metric(numerical_scores),
        "average_actionability": average_metric(actionability_scores),
        "average_normalized_std": average_metric(normalized_deviations)
    }

def run_benchmark(repetitions: int = 3) -> dict:
    """Run the complete AI evaluation benchmark."""

    dataset = load_evaluation_dataset()
    case_results = []

    start_time = datetime.now(timezone.utc)

    print("Starting IsmailReview AI Benchmark")
    print(f"Evaluation cases: {len(dataset)}")
    print(f"Repetitions per case: {repetitions}")
    print(f"Total planned requests: {len(dataset) * repetitions}")

    for index, case in enumerate(dataset, start=1):

        print(
            f"\n[{index}/{len(dataset)}] "
            f"Evaluating {case['id']} - {case['category']}"
        )

        result = benchmark_case(case, repetitions)

        case_results.append(result)

        print(
            f"Successful: {result['successful_attempts']} | "
            f"Failed: {result['failed_attempts']}"
        )

    summary = aggregate_results(case_results)

    end_time = datetime.now(timezone.utc)

    return {
        "metadata": {
            "model": "gpt-5.6",
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "duration_seconds": (
                end_time - start_time
            ).total_seconds(),
            "repetitions": repetitions
        },
        "summary": summary,
        "case_results": case_results
    }

def save_benchmark_report(report: dict) -> Path:
    """Save benchmark results to a timestamped JSON file."""

    results_directory = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "benchmark_results"
    )

    results_directory.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    report_path = (
        results_directory / f"benchmark_{timestamp}.json"
    )

    with report_path.open("x", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    return report_path

if __name__ == "__main__":

    report = run_benchmark(repetitions=3)

    report_path = save_benchmark_report(report)

    print("\nBenchmark Complete")
    print(json.dumps(report["summary"], indent=4))
    print(f"\nReport saved to: {report_path}")