from pathlib import Path

from codecompass_ai.agents.dependency_analyzer import analyze_dependencies
from codecompass_ai.agents.repository_scanner import scan_repository
from codecompass_ai.tools.ast_tool import (
    detect_code_smells,
    extract_api_endpoints_from_tree,
    extract_imports_from_tree,
    parse_python_source,
)
from codecompass_ai.tools.repository import read_repository_file


def test_extract_imports_uses_ast() -> None:
    source = read_repository_file("tests/fixtures/fastapi_sample", "main.py")
    tree = parse_python_source(source, "main.py")
    imports = extract_imports_from_tree(tree, "main.py")
    assert any(item.module == "fastapi" and item.name == "FastAPI" for item in imports)


def test_fastapi_and_flask_endpoint_detection() -> None:
    fastapi_source = read_repository_file("tests/fixtures/fastapi_sample", "main.py")
    fastapi_tree = parse_python_source(fastapi_source, "main.py")
    fastapi_imports = extract_imports_from_tree(fastapi_tree, "main.py")
    assert any(endpoint.path == "/health" for endpoint in extract_api_endpoints_from_tree(fastapi_tree, "main.py", fastapi_imports))

    flask_source = read_repository_file("tests/fixtures/flask_sample", "app.py")
    flask_tree = parse_python_source(flask_source, "app.py")
    flask_imports = extract_imports_from_tree(flask_tree, "app.py")
    endpoints = extract_api_endpoints_from_tree(flask_tree, "app.py", flask_imports)
    assert {endpoint.method for endpoint in endpoints} == {"GET", "POST"}


def test_dependency_graph_detects_local_imports() -> None:
    repo = scan_repository("tests/fixtures/fastapi_sample")
    graph, _smells = analyze_dependencies("tests/fixtures/fastapi_sample", repo)
    assert "main.py" in graph.dependencies
    assert "routers/users.py" in graph.dependencies["main.py"]


def test_code_smell_thresholds_are_measurable() -> None:
    body = "\n".join("    value = 1" for _ in range(80))
    source = f"def large_function():\n{body}\n"
    tree = parse_python_source(source, "example.py")
    smells = detect_code_smells(source, tree, "example.py")
    assert any(smell.smell_type == "large_function" for smell in smells)
