"""Request and call-flow documentation agent behavior."""

from __future__ import annotations

try:
    from claude_agent_sdk import AgentDefinition
except ImportError:  # pragma: no cover
    AgentDefinition = None

from codecompass_ai.models.schemas import AnalysisResult


FLOW_PROMPT = """You are the Flow Agent.
Generate call_flow.md and API summaries from real route decorators and import relationships.
Trace request lifecycle only through components that exist in the repository."""


def generate_call_flow_markdown(result: AnalysisResult) -> str:
    endpoints = result.graph.endpoints
    if endpoints:
        endpoint_lines = [
            f"- `{endpoint.method} {endpoint.path}` handled by `{endpoint.handler}` in `{endpoint.file}`"
            for endpoint in endpoints
        ]
    else:
        endpoint_lines = ["- No HTTP endpoints detected from supported decorators."]

    layers = []
    file_paths = {file.path for file in result.repository.python_files}
    for label, keywords in [
        ("Router", ("router", "routes")),
        ("Service", ("service",)),
        ("Repository", ("repository", "repo")),
        ("Database", ("database", "db")),
    ]:
        matches = sorted(path for path in file_paths if any(keyword in path.lower() for keyword in keywords))
        if matches:
            layers.append(f"{label}: " + ", ".join(f"`{item}`" for item in matches))
    lifecycle = "Request\n↓\n" + "\n↓\n".join(layers) if layers else "No layered request lifecycle detected."

    return "\n".join(
        [
            "# Call Flow",
            "",
            "## Request Lifecycle",
            lifecycle,
            "",
            "## Entry Points",
            "\n".join(endpoint_lines),
            "",
            "## Component Interactions",
            "\n".join(
                f"- `{source}` depends on {', '.join(f'`{target}`' for target in targets)}"
                for source, targets in sorted(result.graph.dependencies.items())
            )
            or "- No local component interactions detected.",
            "",
        ]
    )


def generate_api_summary_markdown(result: AnalysisResult) -> str:
    lines = ["# API Summary", "", "| Method | Endpoint | Handler | File |", "|---|---|---|---|"]
    if not result.graph.endpoints:
        lines.append("| - | - | No endpoints detected | - |")
    for endpoint in result.graph.endpoints:
        lines.append(f"| {endpoint.method} | `{endpoint.path}` | `{endpoint.handler}` | `{endpoint.file}` |")
    lines.append("")
    return "\n".join(lines)


def flow_definition():
    if AgentDefinition is None:
        raise RuntimeError("claude-agent-sdk is not installed.")
    return AgentDefinition(
        description="Finds API endpoints and writes request flow documentation from route evidence.",
        prompt=FLOW_PROMPT,
        tools=[
            "mcp__repo__list_directory",
            "mcp__repo__read_file",
            "mcp__repo__parse_python_ast",
            "mcp__repo__extract_imports",
        ],
        model="sonnet",
    )
