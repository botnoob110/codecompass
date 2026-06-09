"""Measurable evaluation metrics."""

from __future__ import annotations

from pathlib import Path

from codecompass_ai.documentation import referenced_markdown_files
from codecompass_ai.models.schemas import AnalysisResult, EvaluationMetrics


def important_file_accuracy(result: AnalysisResult, expected_files: list[str]) -> float:
    if not expected_files:
        return 1.0
    if not result.docs:
        return 0.0
    markdown = result.docs.important_files
    found = sum(1 for file in expected_files if f"`{file}`" in markdown)
    return found / len(expected_files)


def api_detection_accuracy(result: AnalysisResult, expected_endpoints: list[dict[str, str]]) -> float:
    if not expected_endpoints:
        return 1.0 if not result.graph.endpoints else 0.0
    detected = {(endpoint.method, endpoint.path, endpoint.handler) for endpoint in result.graph.endpoints}
    correct = sum(
        1
        for endpoint in expected_endpoints
        if (endpoint["method"], endpoint["path"], endpoint["handler"]) in detected
    )
    return correct / len(expected_endpoints)


def hallucination_rate(result: AnalysisResult) -> float:
    if not result.docs:
        return 1.0
    existing = {file.path for file in result.repository.files}
    referenced: set[str] = set()
    for content in result.docs.documents().values():
        referenced.update(referenced_markdown_files(content))
    if not referenced:
        return 0.0
    nonexistent = [file for file in referenced if file not in existing]
    return len(nonexistent) / len(referenced)


def beginner_helpfulness_score(result: AnalysisResult, expected_questions: list[str]) -> float:
    if not result.docs:
        return 1.0
    content = result.docs.beginner_questions + "\n" + result.docs.where_to_start
    if not expected_questions:
        return 5.0 if content.strip() else 1.0
    matched = sum(1 for question in expected_questions if question in content)
    return max(1.0, 5.0 * matched / len(expected_questions))


def architecture_completeness_score(result: AnalysisResult) -> float:
    score = 1.0
    if result.repository.python_files:
        score += 1.0
    if result.metadata.frameworks:
        score += 1.0
    if result.graph.endpoints:
        score += 1.0
    if result.graph.dependencies:
        score += 1.0
    return min(score, 5.0)


def aggregate_scores(results: list[tuple[AnalysisResult, dict]]) -> EvaluationMetrics:
    count = len(results)
    if count == 0:
        return EvaluationMetrics(
            important_file_accuracy=0,
            api_detection_accuracy=0,
            hallucination_rate=1,
            beginner_helpfulness_score=1,
            architecture_completeness_score=1,
            repositories_evaluated=0,
        )

    return EvaluationMetrics(
        important_file_accuracy=sum(important_file_accuracy(result, case["expected_files"]) for result, case in results)
        / count,
        api_detection_accuracy=sum(api_detection_accuracy(result, case["expected_endpoints"]) for result, case in results)
        / count,
        hallucination_rate=sum(hallucination_rate(result) for result, _case in results) / count,
        beginner_helpfulness_score=sum(
            beginner_helpfulness_score(result, case.get("expected_questions", [])) for result, case in results
        )
        / count,
        architecture_completeness_score=sum(architecture_completeness_score(result) for result, _case in results)
        / count,
        repositories_evaluated=count,
    )


def write_metrics(metrics: EvaluationMetrics, output_file: str | Path) -> None:
    Path(output_file).write_text(metrics.model_dump_json(indent=2), encoding="utf-8")
