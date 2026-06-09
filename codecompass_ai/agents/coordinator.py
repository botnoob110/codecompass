"""Claude Agent SDK coordinator."""

from __future__ import annotations

import os

from codecompass_ai.agents.architecture_agent import architecture_definition
from codecompass_ai.agents.beginner_agent import beginner_definition
from codecompass_ai.agents.dependency_analyzer import dependency_analyzer_definition
from codecompass_ai.agents.flow_agent import flow_definition
from codecompass_ai.agents.repository_scanner import scanner_definition
from codecompass_ai.agents.tech_detector import tech_detector_definition
from codecompass_ai.tools.sdk_tools import build_repository_mcp_server, require_sdk


COORDINATOR_PROMPT = """You are the Main Coordinator Agent for CodeCompass AI.
Analyze the local repository path using the provided repository MCP tools and specialized subagents.

Required behavior:
- Use the repository-scanner agent for file inventory.
- Use the technology-detector agent for grounded framework detection.
- Use the dependency-analyzer agent for AST import, symbol, and endpoint evidence.
- Use the architecture-agent for architecture.md content.
- Use the flow-agent for call flow and API summaries.
- Use the beginner-agent for onboarding guidance.
- Never mention files, classes, APIs, frameworks, or smells unless tool evidence supports them.
- Return a concise final synthesis of what the subagents found.
"""


async def run_sdk_onboarding(repo_path: str) -> str:
    """Run the live Claude Agent SDK orchestration path."""

    if not os.getenv("ANTHROPIC_API_KEY"):
        raise RuntimeError("ANTHROPIC_API_KEY is required for live Claude Agent SDK runs.")
    require_sdk()

    from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query

    repo_server = build_repository_mcp_server(repo_path)
    agents = {
        "repository-scanner": scanner_definition(),
        "technology-detector": tech_detector_definition(),
        "dependency-analyzer": dependency_analyzer_definition(),
        "architecture-agent": architecture_definition(),
        "flow-agent": flow_definition(),
        "beginner-agent": beginner_definition(),
    }
    options = ClaudeAgentOptions(
        system_prompt=COORDINATOR_PROMPT,
        mcp_servers={"repo": repo_server},
        allowed_tools=["Agent", "mcp__repo__*"],
        agents=agents,
    )

    final_result = ""
    prompt = (
        "Use all required specialized subagents to analyze this repository. "
        "Return a grounded onboarding synthesis and do not edit files."
    )
    async for message in query(prompt=prompt, options=options):
        if isinstance(message, ResultMessage) and message.subtype == "success":
            final_result = message.result or ""
    return final_result
