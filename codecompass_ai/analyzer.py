"""Deterministic repository analysis pipeline."""

from __future__ import annotations

from codecompass_ai.agents.dependency_analyzer import analyze_dependencies
from codecompass_ai.agents.repository_scanner import scan_repository
from codecompass_ai.agents.tech_detector import detect_technology
from codecompass_ai.documentation import build_documentation_bundle
from codecompass_ai.models.schemas import AnalysisMode, AnalysisResult


def analyze_repository(repo_path: str, mode: AnalysisMode = AnalysisMode.OPTIMIZED) -> AnalysisResult:
    repository = scan_repository(repo_path)
    if not repository.python_files:
        raise ValueError("No Python files found. Phase 1 supports Python repositories only.")

    graph, code_smells = analyze_dependencies(repo_path, repository)
    metadata = detect_technology(repository, graph.imports)

    if mode == AnalysisMode.BASELINE:
        graph.endpoints = [endpoint for endpoint in graph.endpoints if "/" not in endpoint.file]
        graph.dependencies = {}
        graph.circular_imports = []
        code_smells = [smell for smell in code_smells if smell.smell_type in {"large_file", "large_function"}]

    result = AnalysisResult(
        repository=repository,
        metadata=metadata,
        graph=graph,
        code_smells=code_smells,
        mode=mode,
    )
    result.docs = build_documentation_bundle(result)
    return result
