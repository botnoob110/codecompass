"""Grounded markdown generation."""

from __future__ import annotations

import re
from pathlib import Path

from codecompass_ai.agents.architecture_agent import generate_architecture_markdown, purpose_for_file
from codecompass_ai.agents.beginner_agent import (
    generate_beginner_questions_markdown,
    generate_where_to_start_markdown,
)
from codecompass_ai.agents.flow_agent import generate_api_summary_markdown, generate_call_flow_markdown
from codecompass_ai.models.schemas import AnalysisResult, DocumentationBundle


def generate_important_files_markdown(result: AnalysisResult) -> str:
    priority = ["main.py", "app.py", "config.py", "database.py", "auth.py"]
    files = result.repository.files
    ordered = []
    for name in priority:
        for file in files:
            if Path(file.path).name == name and file not in ordered:
                ordered.append(file)
    for file in files:
        if file.language == "python" and file not in ordered:
            ordered.append(file)

    lines = ["# Important Files", "", "| File | Purpose |", "|---|---|"]
    if not ordered:
        lines.append("| - | No Python files detected |")
    for file in ordered[:25]:
        lines.append(f"| `{file.path}` | {purpose_for_file(file)} |")
    lines.append("")
    return "\n".join(lines)


def generate_dependencies_markdown(result: AnalysisResult) -> str:
    lines = ["# Dependencies", ""]
    if not result.graph.dependencies:
        lines.append("No local Python import relationships were detected.")
    for source, targets in sorted(result.graph.dependencies.items()):
        lines.append(f"`{source}`")
        for index, target in enumerate(targets):
            branch = "`--" if index == len(targets) - 1 else "|--"
            lines.append(f"{branch} `{target}`")
        lines.append("")
    if result.graph.circular_imports:
        lines.append("## Circular Imports")
        for cycle in result.graph.circular_imports:
            lines.append("- " + " -> ".join(f"`{item}`" for item in cycle))
    lines.append("")
    return "\n".join(lines)


def generate_glossary_markdown(result: AnalysisResult) -> str:
    terms = {}
    for framework in result.metadata.frameworks:
        terms[framework] = f"Detected framework from imports in the repository."
    for endpoint in result.graph.endpoints:
        terms.setdefault("Endpoint", "A route exposed by a web framework decorator.")
        terms.setdefault("Handler", "The Python function that handles a detected route.")
        if "router" in endpoint.file.lower():
            terms.setdefault("Router", "A module containing HTTP route declarations.")
    for file in result.repository.python_files:
        lower = file.path.lower()
        if "service" in lower:
            terms.setdefault("Service", "A module that likely contains business logic.")
        if "database" in lower or "db" in lower:
            terms.setdefault("Database", "A module related to persistence or connection setup.")
        if "auth" in lower:
            terms.setdefault("Authentication", "Code related to identifying or authorizing users.")

    lines = ["# Glossary", ""]
    if not terms:
        lines.append("No domain-specific concepts were detected from repository evidence.")
    for term, definition in sorted(terms.items()):
        lines.append(f"- **{term}:** {definition}")
    lines.append("")
    return "\n".join(lines)


def generate_code_smells_markdown(result: AnalysisResult) -> str:
    lines = ["# Code Smells", ""]
    if not result.code_smells:
        lines.append("No supported code smells were detected.")
    for smell in result.code_smells:
        location = f":{smell.line}" if smell.line else ""
        lines.append(f"- `{smell.file}{location}` [{smell.smell_type}] {smell.detail}")
    lines.append("")
    return "\n".join(lines)


def generate_project_summary_markdown(result: AnalysisResult) -> str:
    frameworks = ", ".join(result.metadata.frameworks) if result.metadata.frameworks else "None detected"
    lines = [
        "# Project Summary",
        "",
        "## Purpose",
        "The project purpose is inferred from repository structure, entry points, imports, and route evidence.",
        "",
        "## Technologies",
        f"- Frameworks: {frameworks}",
        f"- Libraries: {', '.join(result.metadata.libraries[:12]) if result.metadata.libraries else 'None detected'}",
        "",
        "## Counts",
        f"- Number of files: {len(result.repository.files)}",
        f"- Number of modules: {len(result.repository.python_files)}",
        "",
    ]
    return "\n".join(lines)


def build_documentation_bundle(result: AnalysisResult) -> DocumentationBundle:
    return DocumentationBundle(
        architecture=generate_architecture_markdown(result),
        call_flow=generate_call_flow_markdown(result),
        important_files=generate_important_files_markdown(result),
        where_to_start=generate_where_to_start_markdown(result),
        beginner_questions=generate_beginner_questions_markdown(result),
        dependencies=generate_dependencies_markdown(result),
        api_summary=generate_api_summary_markdown(result),
        glossary=generate_glossary_markdown(result),
        code_smells=generate_code_smells_markdown(result),
        project_summary=generate_project_summary_markdown(result),
    )


def write_documentation(bundle: DocumentationBundle, output_dir: str | Path) -> None:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    for filename, content in bundle.documents().items():
        (output_path / filename).write_text(content, encoding="utf-8")


def referenced_markdown_files(markdown: str) -> set[str]:
    backtick_refs = set(re.findall(r"`([^`]+\.(?:py|md|toml|json|yaml|yml|txt))(?::\d+)?`", markdown))
    table_refs = set(re.findall(r"\|\s*([^|\s]+\.(?:py|md|toml|json|yaml|yml|txt))\s*\|", markdown))
    return {ref.strip() for ref in backtick_refs | table_refs if not ref.startswith("-")}
