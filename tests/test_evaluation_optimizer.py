from codecompass_ai.analyzer import analyze_repository
from codecompass_ai.evaluation.metrics import hallucination_rate
from codecompass_ai.evaluation.run_evaluation import run_evaluation
from codecompass_ai.models.schemas import AnalysisMode


def test_generated_docs_reference_existing_files_only() -> None:
    result = analyze_repository("tests/fixtures/fastapi_sample")
    assert hallucination_rate(result) == 0.0


def test_optimized_evaluation_improves_over_baseline() -> None:
    baseline = run_evaluation(mode=AnalysisMode.BASELINE)
    optimized = run_evaluation(mode=AnalysisMode.OPTIMIZED)
    assert optimized.api_detection_accuracy >= baseline.api_detection_accuracy
    assert optimized.architecture_completeness_score > baseline.architecture_completeness_score
    assert optimized.hallucination_rate <= 0.05
