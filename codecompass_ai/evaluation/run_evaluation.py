"""Evaluation harness entry point."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from codecompass_ai.analyzer import analyze_repository
from codecompass_ai.evaluation.metrics import aggregate_scores, write_metrics
from codecompass_ai.models.schemas import AnalysisMode, EvaluationMetrics


def load_cases(test_cases_path: str | Path) -> list[dict]:
    return json.loads(Path(test_cases_path).read_text(encoding="utf-8"))


def run_evaluation(
    mode: AnalysisMode = AnalysisMode.OPTIMIZED,
    test_cases_path: str | Path = "codecompass_ai/evaluation/test_cases.json",
    metrics_output: str | Path | None = None,
) -> EvaluationMetrics:
    cases = load_cases(test_cases_path)
    results = [(analyze_repository(case["repo"], mode=mode), case) for case in cases]
    metrics = aggregate_scores(results)
    if metrics_output:
        write_metrics(metrics, metrics_output)
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="Run CodeCompass AI evaluation.")
    parser.add_argument("--mode", choices=[item.value for item in AnalysisMode], default=AnalysisMode.OPTIMIZED.value)
    parser.add_argument("--test-cases", default="codecompass_ai/evaluation/test_cases.json")
    parser.add_argument("--output", default=None)
    args = parser.parse_args()
    metrics = run_evaluation(AnalysisMode(args.mode), args.test_cases, args.output)
    print(metrics.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
