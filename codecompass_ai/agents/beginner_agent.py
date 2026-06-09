"""Beginner onboarding documentation agent behavior."""

from __future__ import annotations

from pathlib import Path

try:
    from claude_agent_sdk import AgentDefinition
except ImportError:  # pragma: no cover
    AgentDefinition = None

from codecompass_ai.models.schemas import AnalysisResult


BEGINNER_PROMPT = """You are the Beginner Assistant Agent.
Generate where_to_start.md and beginner_questions.md for a new developer.
Only reference files that exist in the scanned repository."""


PRIORITY_NAMES = ["main.py", "app.py", "config.py", "database.py", "auth.py"]
PRIORITY_TERMS = ["router", "routes", "service", "database", "db", "model", "schema", "test"]


def ordered_learning_files(result: AnalysisResult) -> list[str]:
    files = [file.path for file in result.repository.python_files]
    selected: list[str] = []
    for name in PRIORITY_NAMES:
        for path in files:
            if Path(path).name == name and path not in selected:
                selected.append(path)
    for term in PRIORITY_TERMS:
        for path in files:
            if term in path.lower() and path not in selected:
                selected.append(path)
    for path in files:
        if path not in selected:
            selected.append(path)
    return selected


def find_file(result: AnalysisResult, *terms: str) -> str | None:
    for file in ordered_learning_files(result):
        if any(term in file.lower() for term in terms):
            return file
    return None


def generate_where_to_start_markdown(result: AnalysisResult) -> str:
    files = ordered_learning_files(result)[:10]
    lines = ["# Where To Start", ""]
    if not files:
        lines.append("No Python files were detected.")
    for index, file in enumerate(files, start=1):
        lines.append(f"{index}. `{file}`")
    lines.append("")
    return "\n".join(lines)


def generate_beginner_questions_markdown(result: AnalysisResult) -> str:
    questions: list[tuple[str, str]] = []
    auth = find_file(result, "auth")
    routes = find_file(result, "router", "routes", "app.py", "main.py")
    app_init = find_file(result, "main.py", "app.py")
    db = find_file(result, "database", "db")
    config = find_file(result, "config", "settings")
    if auth:
        questions.append(("Where is authentication implemented?", auth))
    if routes:
        questions.append(("Where are routes defined?", routes))
    if app_init:
        questions.append(("Which file initializes the app?", app_init))
    if db:
        questions.append(("Where does database connection happen?", db))
    if config:
        questions.append(("Where is configuration defined?", config))
    first_file = ordered_learning_files(result)[0] if result.repository.python_files else None
    if first_file:
        questions.append(("What file should I read first?", first_file))

    lines = ["# Beginner Questions", ""]
    for question, answer in questions:
        lines.extend([f"**Q:** {question}", "", f"**A:** `{answer}`", ""])
    if not questions:
        lines.append("No grounded beginner questions could be generated.")
    return "\n".join(lines)


def beginner_definition():
    if AgentDefinition is None:
        raise RuntimeError("claude-agent-sdk is not installed.")
    return AgentDefinition(
        description="Creates beginner onboarding docs and questions using only existing repository files.",
        prompt=BEGINNER_PROMPT,
        tools=["mcp__repo__list_directory", "mcp__repo__read_file", "mcp__repo__search_keyword"],
        model="sonnet",
    )
