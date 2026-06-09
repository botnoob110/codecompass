"""CodeCompass AI command-line interface."""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path

from dotenv import load_dotenv

from codecompass_ai.agents.coordinator import run_sdk_onboarding
from codecompass_ai.analyzer import analyze_repository
from codecompass_ai.documentation import write_documentation
from codecompass_ai.evaluation.run_evaluation import run_evaluation
from codecompass_ai.models.schemas import AnalysisMode
from codecompass_ai.optimizer.optimize import run_optimizer


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="CodeCompass AI - multi-agent codebase onboarding system.")
    parser.add_argument("--repo", help="Local repository path to analyze.")
    parser.add_argument("--output", default="output", help="Folder for generated onboarding markdown.")
    parser.add_argument("--mode", choices=[item.value for item in AnalysisMode], default=AnalysisMode.OPTIMIZED.value)
    parser.add_argument("--use-sdk", action="store_true", help="Run the live Claude Agent SDK coordinator before writing docs.")
    parser.add_argument("--run-evaluation", action="store_true", help="Run the measurable evaluation harness.")
    parser.add_argument("--run-optimizer", action="store_true", help="Run baseline and optimized evaluations.")
    return parser.parse_args()


def analyze_and_write(repo: str, output: str, mode: AnalysisMode, use_sdk: bool) -> None:
    if use_sdk:
        sdk_summary = asyncio.run(run_sdk_onboarding(repo))
        if sdk_summary:
            print("Claude Agent SDK synthesis:")
            print(sdk_summary)
    result = analyze_repository(repo, mode=mode)
    if not result.docs:
        raise RuntimeError("Documentation generation failed.")
    write_documentation(result.docs, output)
    print(f"Generated onboarding docs in {Path(output).resolve()}")


def main() -> None:
    load_dotenv()
    args = parse_args()

    if args.run_optimizer:
        run_optimizer(".")
        print("Wrote baseline_metrics.json, optimized_metrics.json, and improvement_report.md")
        return

    if args.run_evaluation:
        mode = AnalysisMode(args.mode)
        metrics_file = "baseline_metrics.json" if mode == AnalysisMode.BASELINE else "optimized_metrics.json"
        metrics = run_evaluation(mode=mode, metrics_output=metrics_file)
        print(metrics.model_dump_json(indent=2))
        return

    if not args.repo:
        raise SystemExit("Provide --repo, --run-evaluation, or --run-optimizer.")

    analyze_and_write(args.repo, args.output, AnalysisMode(args.mode), args.use_sdk)


if __name__ == "__main__":
    main()
