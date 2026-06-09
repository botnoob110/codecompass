"""AST-based Python analysis utilities."""

from __future__ import annotations

import ast
from pathlib import Path

from codecompass_ai.models.schemas import ApiEndpoint, CodeSmell, ImportReference, SymbolReference
from codecompass_ai.tools.repository import RepositoryAccessError, read_repository_file

HTTP_METHODS = {"get", "post", "put", "patch", "delete", "options", "head"}
FRAMEWORK_IMPORTS = {
    "fastapi": "FastAPI",
    "flask": "Flask",
    "django": "Django",
    "streamlit": "Streamlit",
    "langchain": "LangChain",
    "langgraph": "LangGraph",
    "sqlalchemy": "SQLAlchemy",
}


def parse_python_source(source: str, filename: str = "<unknown>") -> ast.AST:
    return ast.parse(source, filename=filename)


def parse_python_file(repo_path: str | Path, relative_file: str) -> ast.AST:
    source = read_repository_file(repo_path, relative_file)
    try:
        return parse_python_source(source, relative_file)
    except SyntaxError as exc:
        raise RepositoryAccessError(f"Cannot parse Python file {relative_file}: {exc}") from exc


def dotted_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        parent = dotted_name(node.value)
        return f"{parent}.{node.attr}" if parent else node.attr
    if isinstance(node, ast.Call):
        return dotted_name(node.func)
    return ""


def literal_string(node: ast.AST) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def literal_string_list(node: ast.AST) -> list[str]:
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        return [value for item in node.elts if (value := literal_string(item))]
    value = literal_string(node)
    return [value] if value else []


def extract_imports_from_tree(tree: ast.AST, relative_file: str) -> list[ImportReference]:
    imports: list[ImportReference] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(ImportReference(file=relative_file, module=alias.name))
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            for alias in node.names:
                imports.append(
                    ImportReference(
                        file=relative_file,
                        module=module,
                        name=alias.name,
                        level=node.level,
                    )
                )
    return imports


def extract_symbols_from_tree(tree: ast.AST, relative_file: str) -> list[SymbolReference]:
    symbols: list[SymbolReference] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            symbols.append(
                SymbolReference(
                    file=relative_file,
                    name=node.name,
                    kind="class",
                    line=node.lineno,
                    end_line=getattr(node, "end_lineno", None),
                    decorators=[dotted_name(decorator) for decorator in node.decorator_list],
                )
            )
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            symbols.append(
                SymbolReference(
                    file=relative_file,
                    name=node.name,
                    kind="function",
                    line=node.lineno,
                    end_line=getattr(node, "end_lineno", None),
                    decorators=[dotted_name(decorator) for decorator in node.decorator_list],
                )
            )
    return symbols


def extract_api_endpoints_from_tree(
    tree: ast.AST,
    relative_file: str,
    imports: list[ImportReference],
) -> list[ApiEndpoint]:
    imported_modules = {item.module.split(".")[0].lower() for item in imports}
    endpoints: list[ApiEndpoint] = []
    framework = "FastAPI" if "fastapi" in imported_modules else "Flask" if "flask" in imported_modules else ""

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for decorator in node.decorator_list:
            call = decorator if isinstance(decorator, ast.Call) else None
            if call is None:
                continue
            decorator_name = dotted_name(call.func)
            method = decorator_name.rsplit(".", maxsplit=1)[-1].lower()
            path = literal_string(call.args[0]) if call.args else None
            if not path:
                continue
            methods = [method]
            if method == "route":
                methods = ["get"]
                for keyword in call.keywords:
                    if keyword.arg == "methods":
                        methods = [item.lower() for item in literal_string_list(keyword.value)] or methods
            methods = [item for item in methods if item in HTTP_METHODS]
            if not methods:
                continue
            inferred_framework = framework or ("FastAPI" if decorator_name.startswith("app.") else "Flask")
            for detected_method in methods:
                endpoints.append(
                    ApiEndpoint(
                        file=relative_file,
                        method=detected_method.upper(),
                        path=path,
                        handler=node.name,
                        line=node.lineno,
                        framework=inferred_framework,
                    )
                )
    return endpoints


def max_nesting_depth(node: ast.AST, current: int = 0) -> int:
    nesting_nodes = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith, ast.Try)
    next_depth = current + 1 if isinstance(node, nesting_nodes) else current
    child_depths = [max_nesting_depth(child, next_depth) for child in ast.iter_child_nodes(node)]
    return max([next_depth, *child_depths])


def detect_code_smells(source: str, tree: ast.AST, relative_file: str) -> list[CodeSmell]:
    smells: list[CodeSmell] = []
    line_count = len(source.splitlines())
    if line_count >= 500:
        smells.append(
            CodeSmell(
                file=relative_file,
                smell_type="large_file",
                detail=f"File has {line_count} lines, meeting the 500+ line threshold.",
            )
        )

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            end_line = getattr(node, "end_lineno", node.lineno)
            function_lines = end_line - node.lineno + 1
            if function_lines >= 80:
                smells.append(
                    CodeSmell(
                        file=relative_file,
                        smell_type="large_function",
                        detail=f"Function {node.name} has {function_lines} lines, meeting the 80+ line threshold.",
                        line=node.lineno,
                    )
                )
            depth = max_nesting_depth(node)
            if depth >= 4:
                smells.append(
                    CodeSmell(
                        file=relative_file,
                        smell_type="excessive_nesting",
                        detail=f"Function {node.name} reaches nesting depth {depth}, meeting the 4+ level threshold.",
                        line=node.lineno,
                    )
                )
    return smells


def detect_frameworks(imports: list[ImportReference]) -> list[str]:
    frameworks: set[str] = set()
    for item in imports:
        root = item.module.split(".")[0].lower()
        if root in FRAMEWORK_IMPORTS:
            frameworks.add(FRAMEWORK_IMPORTS[root])
    return sorted(frameworks)
