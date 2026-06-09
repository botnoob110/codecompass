"""Architecture documentation agent behavior."""

from __future__ import annotations

try:
    from claude_agent_sdk import AgentDefinition
except ImportError:  # pragma: no cover
    AgentDefinition = None

from codecompass_ai.models.schemas import AnalysisResult, FileInfo


ARCHITECTURE_PROMPT = """You are the Architecture Agent.
Generate architecture.md from structured repository evidence. Include overview, tech stack, components,
external integrations, and component relationships. Only describe components that actually exist."""


def purpose_for_file(file: FileInfo) -> str:
    name = file.path.rsplit("/", maxsplit=1)[-1]
    lowered = file.path.lower()
    if name in {"main.py", "app.py"}:
        return "Application entry point or web app initialization."
    if "config" in lowered:
        return "Configuration settings."
    if "database" in lowered or "db" in lowered:
        return "Database connection or persistence layer."
    if "auth" in lowered:
        return "Authentication or authorization logic."
    if "router" in lowered or "routes" in lowered:
        return "HTTP route definitions."
    if "service" in lowered:
        return "Business logic service layer."
    if file.language == "python":
        return "Python module."
    return f"{file.language.title()} file."


def generate_architecture_markdown(result: AnalysisResult) -> str:
    metadata = result.metadata
    graph = result.graph
    frameworks = ", ".join(metadata.frameworks) if metadata.frameworks else "No supported framework detected"
    libraries = ", ".join(metadata.libraries[:12]) if metadata.libraries else "No third-party imports detected"
    components = "\n".join(
        f"- `{file.path}`: {purpose_for_file(file)}" for file in result.repository.python_files[:20]
    )
    integrations = (
        "\n".join(f"- `{service}`" for service in metadata.external_services)
        if metadata.external_services
        else "- No external services detected from imports."
    )
    relationships = []
    for source, targets in sorted(graph.dependencies.items()):
        for target in targets:
            relationships.append(f"- `{source}` imports `{target}`")
    if not relationships:
        relationships.append("- No local module-to-module imports detected.")

    return "\n".join(
        [
            "# Architecture",
            "",
            "## Overview",
            f"This repository contains {len(result.repository.python_files)} Python modules. "
            "The architecture summary is generated only from scanned files, imports, and AST evidence.",
            "",
            "## Tech Stack",
            f"- Frameworks: {frameworks}",
            f"- Libraries: {libraries}",
            "",
            "## Components",
            components or "- No Python components detected.",
            "",
            "## External Integrations",
            integrations,
            "",
            "## Component Relationships",
            "\n".join(relationships),
            "",
        ]
    )


def architecture_definition():
    if AgentDefinition is None:
        raise RuntimeError("claude-agent-sdk is not installed.")
    return AgentDefinition(
        description="Generates architecture.md from grounded repository metadata and dependency evidence.",
        prompt=ARCHITECTURE_PROMPT,
        tools=["mcp__repo__list_directory", "mcp__repo__read_file", "mcp__repo__extract_imports"],
        model="sonnet",
    )
