"""Repository scanner agent behavior."""

from __future__ import annotations

try:
    from claude_agent_sdk import AgentDefinition
except ImportError:  # pragma: no cover
    AgentDefinition = None

from codecompass_ai.models.schemas import RepositoryStructure
from codecompass_ai.tools.repository import list_repository


SCANNER_PROMPT = """You are the Repository Scanner Agent.
Use list_directory to inspect the repository. Return only grounded facts from the tool output:
- repository tree
- Python files
- important top-level files
- ignored folders that were not scanned
Do not invent files or folders."""


def scan_repository(repo_path: str) -> RepositoryStructure:
    return list_repository(repo_path)


def scanner_definition():
    if AgentDefinition is None:
        raise RuntimeError("claude-agent-sdk is not installed.")
    return AgentDefinition(
        description="Builds the repository tree and Python file inventory from real directory data.",
        prompt=SCANNER_PROMPT,
        tools=["mcp__repo__list_directory"],
        model="sonnet",
    )
