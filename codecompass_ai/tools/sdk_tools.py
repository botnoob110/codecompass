"""Claude Agent SDK tool wrappers for repository inspection."""

from __future__ import annotations

import ast
from typing import Any

try:
    from claude_agent_sdk import ToolAnnotations, create_sdk_mcp_server, tool
except ImportError:  # pragma: no cover - exercised only before dependency install
    ToolAnnotations = None
    create_sdk_mcp_server = None
    tool = None

from codecompass_ai.tools.ast_tool import extract_imports_from_tree, parse_python_source
from codecompass_ai.tools.repository import list_repository, read_repository_file, search_repository

EMPTY_SCHEMA: dict[str, Any] = {"type": "object", "properties": {}, "additionalProperties": False}
PATH_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {"path": {"type": "string", "description": "Repository-relative file path."}},
    "required": ["path"],
    "additionalProperties": False,
}
KEYWORD_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {"keyword": {"type": "string", "description": "Case-insensitive keyword to search for."}},
    "required": ["keyword"],
    "additionalProperties": False,
}


def sdk_available() -> bool:
    return tool is not None and create_sdk_mcp_server is not None


def require_sdk() -> None:
    if not sdk_available():
        raise RuntimeError("claude-agent-sdk is not installed. Run: pip install -r requirements.txt")


def build_repository_mcp_server(repo_path: str):
    """Build an in-process MCP server exposing read-only repository tools."""

    require_sdk()

    @tool(
        "list_directory",
        "Return the repository tree and file inventory, excluding ignored directories.",
        EMPTY_SCHEMA,
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False),
    )
    async def list_directory(args: dict[str, Any]) -> dict[str, Any]:
        structure = list_repository(repo_path)
        return {
            "content": [{"type": "text", "text": "\n".join(structure.tree)}],
            "structuredContent": structure.model_dump(),
        }

    @tool(
        "read_file",
        "Read a UTF-8 text file from the repository by relative path.",
        PATH_SCHEMA,
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False),
    )
    async def read_file(args: dict[str, Any]) -> dict[str, Any]:
        content = read_repository_file(repo_path, args["path"])
        return {"content": [{"type": "text", "text": content}]}

    @tool(
        "search_keyword",
        "Search the repository for a keyword and return grounded file and line matches.",
        KEYWORD_SCHEMA,
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False),
    )
    async def search_keyword(args: dict[str, Any]) -> dict[str, Any]:
        matches = search_repository(repo_path, args["keyword"])
        return {
            "content": [{"type": "text", "text": str(matches)}],
            "structuredContent": {"matches": matches},
        }

    @tool(
        "parse_python_ast",
        "Parse a Python file with ast.parse and return a compact AST summary.",
        PATH_SCHEMA,
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False),
    )
    async def parse_python_ast(args: dict[str, Any]) -> dict[str, Any]:
        source = read_repository_file(repo_path, args["path"])
        tree = parse_python_source(source, args["path"])
        nodes = [type(node).__name__ for node in ast.walk(tree)]
        return {
            "content": [{"type": "text", "text": f"Parsed {args['path']} with {len(nodes)} AST nodes."}],
            "structuredContent": {"node_count": len(nodes), "node_types": sorted(set(nodes))},
        }

    @tool(
        "extract_imports",
        "Return Python import relationships from a file using ast.parse.",
        PATH_SCHEMA,
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False),
    )
    async def extract_imports(args: dict[str, Any]) -> dict[str, Any]:
        source = read_repository_file(repo_path, args["path"])
        tree = parse_python_source(source, args["path"])
        imports = extract_imports_from_tree(tree, args["path"])
        return {
            "content": [{"type": "text", "text": "\n".join(item.model_dump_json() for item in imports)}],
            "structuredContent": {"imports": [item.model_dump() for item in imports]},
        }

    return create_sdk_mcp_server(
        name="repo",
        version="1.0.0",
        tools=[list_directory, read_file, search_keyword, parse_python_ast, extract_imports],
    )
