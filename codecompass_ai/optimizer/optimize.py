"""Optimizer harness comparing baseline and optimized retrieval."""

from __future__ import annotations

import argparse
from pathlib import Path

from codecompass_ai.evaluation.run_evaluation import run_evaluation
from codecompass_ai.models.schemas import AnalysisMode, EvaluationMetrics


def pct(value: float) -> str:
    return f"{value * 100:.1f}%"


def score(value: float) -> str:
    return f"{value:.2f}"


def render_improvement_report(baseline: EvaluationMetrics, optimized: EvaluationMetrics) -> str:
    rows = [
        ("Important File Accuracy", pct(baseline.important_file_accuracy), pct(optimized.important_file_accuracy)),
        ("API Detection Accuracy", pct(baseline.api_detection_accuracy), pct(optimized.api_detection_accuracy)),
        ("Hallucination Rate", pct(baseline.hallucination_rate), pct(optimized.hallucination_rate)),
        ("Beginner Helpfulness Score", score(baseline.beginner_helpfulness_score), score(optimized.beginner_helpfulness_score)),
        (
            "Architecture Completeness Score",
            score(baseline.architecture_completeness_score),
            score(optimized.architecture_completeness_score),
        ),
    ]
    lines = [
        "# Improvement Report",
        "",
        "The baseline uses simple retrieval: root-level API detection and no dependency graph context.",
        "The optimized version adds AST dependency tracing, import graph traversal, nested route discovery, and richer context selection.",
        "",
        "| Metric | Before | After |",
        "|---|---:|---:|",
    ]
    lines.extend(f"| {name} | {before} | {after} |" for name, before, after in rows)
    lines.append("")
    return "\n".join(lines)


def run_optimizer(output_dir: str | Path = ".") -> tuple[EvaluationMetrics, EvaluationMetrics]:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    baseline = run_evaluation(
        mode=AnalysisMode.BASELINE,
        metrics_output=output_path / "baseline_metrics.json",
    )
    optimized = run_evaluation(
        mode=AnalysisMode.OPTIMIZED,
        metrics_output=output_path / "optimized_metrics.json",
    )
    (output_path / "improvement_report.md").write_text(
        render_improvement_report(baseline, optimized),
        encoding="utf-8",
    )
    return baseline, optimized


def main() -> None:
    parser = argparse.ArgumentParser(description="Run CodeCompass AI optimizer.")
    parser.add_argument("--output-dir", default=".")
    args = parser.parse_args()
    baseline, optimized = run_optimizer(args.output_dir)
    print(render_improvement_report(baseline, optimized))


if __name__ == "__main__":
    main()
