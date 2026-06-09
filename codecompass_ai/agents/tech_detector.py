"""Technology detector agent behavior."""

from __future__ import annotations

from pathlib import Path

try:
    from claude_agent_sdk import AgentDefinition
except ImportError:  # pragma: no cover
    AgentDefinition = None

from codecompass_ai.models.schemas import ImportReference, ProjectMetadata, RepositoryStructure
from codecompass_ai.tools.ast_tool import detect_frameworks


TECH_DETECTOR_PROMPT = """You are the Technology Detector Agent.
Use list_directory, read_file, and extract_imports. Detect frameworks only from real imports or repository files.
Report FastAPI, Flask, Django, Streamlit, LangChain, LangGraph, and SQLAlchemy only when evidence exists.
Do not hallucinate frameworks."""


def detect_technology(
    repository: RepositoryStructure,
    imports: list[ImportReference],
) -> ProjectMetadata:
    frameworks = detect_frameworks(imports)
    libraries = sorted({item.module.split(".")[0] for item in imports if item.module})
    package_files = [
        file.path
        for file in repository.files
        if Path(file.path).name in {"pyproject.toml", "requirements.txt", "setup.py", "Pipfile", "poetry.lock"}
    ]
    entry_points = [
        file.path
        for file in repository.python_files
        if Path(file.path).name in {"main.py", "app.py", "manage.py", "server.py"}
    ]
    external_services = []
    for item in imports:
        root = item.module.split(".")[0].lower()
        if root in {"boto3", "redis", "celery", "requests", "httpx", "openai", "anthropic"}:
            external_services.append(root)

    return ProjectMetadata(
        frameworks=frameworks,
        libraries=libraries,
        package_files=package_files,
        entry_points=entry_points,
        external_services=sorted(set(external_services)),
    )


def tech_detector_definition():
    if AgentDefinition is None:
        raise RuntimeError("claude-agent-sdk is not installed.")
    return AgentDefinition(
        description="Detects Python frameworks and libraries from real imports and package files.",
        prompt=TECH_DETECTOR_PROMPT,
        tools=["mcp__repo__list_directory", "mcp__repo__read_file", "mcp__repo__extract_imports"],
        model="sonnet",
    )
