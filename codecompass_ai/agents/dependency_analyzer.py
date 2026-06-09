"""Dependency analyzer agent behavior."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

try:
    from claude_agent_sdk import AgentDefinition
except ImportError:  # pragma: no cover
    AgentDefinition = None

from codecompass_ai.models.schemas import CodeSmell, DependencyGraph, ImportReference, RepositoryStructure
from codecompass_ai.tools.ast_tool import (
    detect_code_smells,
    extract_api_endpoints_from_tree,
    extract_imports_from_tree,
    extract_symbols_from_tree,
    parse_python_source,
)
from codecompass_ai.tools.repository import read_repository_file


DEPENDENCY_PROMPT = """You are the Dependency Analyzer Agent.
Use parse_python_ast and extract_imports. Build dependency relationships from ast.parse output only.
Extract imports, classes, functions, decorators, and route decorators. Do not use regex parsing."""


def module_name_for(file_path: str) -> str:
    path = Path(file_path)
    if path.name == "__init__.py":
        return ".".join(path.parent.parts)
    return ".".join(path.with_suffix("").parts)


def resolve_local_import(
    import_ref: ImportReference,
    current_file: str,
    module_to_file: dict[str, str],
) -> str | None:
    current_module = module_name_for(current_file)
    if import_ref.level > 0:
        base_parts = current_module.split(".")[:-import_ref.level]
        target_module = ".".join([*base_parts, import_ref.module]).strip(".")
    else:
        target_module = import_ref.module
    candidates = [target_module]
    if import_ref.name:
        candidates.append(f"{target_module}.{import_ref.name}".strip("."))
    for candidate in candidates:
        if candidate in module_to_file:
            return module_to_file[candidate]
    top_level = target_module.split(".")[0]
    for module, file in module_to_file.items():
        if module == top_level or module.endswith(f".{top_level}"):
            return file
    return None


def find_cycles(dependencies: dict[str, list[str]]) -> list[list[str]]:
    cycles: list[list[str]] = []
    visiting: set[str] = set()
    visited: set[str] = set()
    stack: list[str] = []

    def visit(node: str) -> None:
        if node in visiting:
            start = stack.index(node)
            cycle = stack[start:] + [node]
            if cycle not in cycles:
                cycles.append(cycle)
            return
        if node in visited:
            return
        visiting.add(node)
        stack.append(node)
        for child in dependencies.get(node, []):
            visit(child)
        stack.pop()
        visiting.remove(node)
        visited.add(node)

    for node in dependencies:
        visit(node)
    return cycles


def analyze_dependencies(repo_path: str, repository: RepositoryStructure) -> tuple[DependencyGraph, list]:
    imports = []
    symbols = []
    endpoints = []
    smells = []
    module_to_file = {module_name_for(file.path): file.path for file in repository.python_files}
    dependencies: dict[str, set[str]] = defaultdict(set)

    for file in repository.python_files:
        source = read_repository_file(repo_path, file.path)
        tree = parse_python_source(source, file.path)
        file_imports = extract_imports_from_tree(tree, file.path)
        imports.extend(file_imports)
        symbols.extend(extract_symbols_from_tree(tree, file.path))
        endpoints.extend(extract_api_endpoints_from_tree(tree, file.path, file_imports))
        smells.extend(detect_code_smells(source, tree, file.path))
        for item in file_imports:
            target = resolve_local_import(item, file.path, module_to_file)
            if target and target != file.path:
                dependencies[file.path].add(target)

    dependency_lists = {file: sorted(targets) for file, targets in dependencies.items()}
    graph = DependencyGraph(
        imports=imports,
        symbols=symbols,
        endpoints=endpoints,
        dependencies=dependency_lists,
        circular_imports=find_cycles(dependency_lists),
    )
    for cycle in graph.circular_imports:
        if cycle:
            smells.append(
                CodeSmell(
                    file=cycle[0],
                    smell_type="circular_import",
                    detail="Circular import detected: " + " -> ".join(cycle),
                )
            )
    return graph, smells


def dependency_analyzer_definition():
    if AgentDefinition is None:
        raise RuntimeError("claude-agent-sdk is not installed.")
    return AgentDefinition(
        description="Uses Python AST to extract imports, symbols, decorators, endpoints, and dependency graph.",
        prompt=DEPENDENCY_PROMPT,
        tools=[
            "mcp__repo__list_directory",
            "mcp__repo__read_file",
            "mcp__repo__parse_python_ast",
            "mcp__repo__extract_imports",
        ],
        model="sonnet",
    )
