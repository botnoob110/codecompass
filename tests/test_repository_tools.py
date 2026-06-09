from pathlib import Path

import pytest

from codecompass_ai.tools.repository import (
    RepositoryAccessError,
    list_repository,
    read_repository_file,
    safe_resolve,
    search_repository,
)


FIXTURE = Path("tests/fixtures/fastapi_sample")


def test_list_repository_ignores_configured_directories() -> None:
    structure = list_repository(FIXTURE)
    assert "main.py" in [Path(file.path).name for file in structure.python_files]
    assert all("__pycache__" not in file.path for file in structure.files)


def test_safe_resolve_blocks_path_escape() -> None:
    root = FIXTURE.resolve()
    with pytest.raises(RepositoryAccessError):
        safe_resolve(root, "../context.md")


def test_read_file_and_search_keyword() -> None:
    content = read_repository_file(FIXTURE, "main.py")
    assert "FastAPI" in content
    matches = search_repository(FIXTURE, "health")
    assert any(match["file"] == "main.py" for match in matches)
