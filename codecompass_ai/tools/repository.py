"""Safe repository traversal helpers."""

from __future__ import annotations

from pathlib import Path

from codecompass_ai.models.schemas import FileInfo, RepositoryStructure, relative_path

IGNORED_DIRECTORIES = {
    ".git",
    "venv",
    ".venv",
    "node_modules",
    "__pycache__",
    "dist",
    "build",
    ".env",
    "migrations",
}

TEXT_EXTENSIONS = {
    ".py": "python",
    ".md": "markdown",
    ".txt": "text",
    ".toml": "toml",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".json": "json",
    ".ini": "ini",
    ".cfg": "config",
}


class RepositoryAccessError(ValueError):
    """Raised when a path escapes or cannot be read from the repository."""


def resolve_repo_root(repo_path: str | Path) -> Path:
    root = Path(repo_path).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise RepositoryAccessError(f"Repository path does not exist or is not a directory: {repo_path}")
    return root


def safe_resolve(root: Path, relative_file: str | Path) -> Path:
    candidate = (root / relative_file).resolve()
    if root != candidate and root not in candidate.parents:
        raise RepositoryAccessError(f"Path escapes repository root: {relative_file}")
    return candidate


def is_ignored(path: Path) -> bool:
    return any(part in IGNORED_DIRECTORIES for part in path.parts)


def language_for(path: Path) -> str:
    return TEXT_EXTENSIONS.get(path.suffix.lower(), "unknown")


def list_repository(repo_path: str | Path) -> RepositoryStructure:
    root = resolve_repo_root(repo_path)
    tree: list[str] = []
    files: list[FileInfo] = []

    for path in sorted(root.rglob("*"), key=lambda item: item.as_posix().lower()):
        rel = relative_path(root, path)
        if is_ignored(Path(rel)):
            continue
        depth = len(Path(rel).parts) - 1
        prefix = "  " * depth
        if path.is_dir():
            tree.append(f"{prefix}{path.name}/")
            continue
        language = language_for(path)
        line_count = 0
        if language in {"python", "markdown", "text", "toml", "yaml", "json", "ini", "config"}:
            try:
                line_count = len(path.read_text(encoding="utf-8", errors="replace").splitlines())
            except OSError:
                line_count = 0
        tree.append(f"{prefix}{path.name}")
        files.append(
            FileInfo(
                path=rel,
                language=language,
                line_count=line_count,
                size_bytes=path.stat().st_size,
            )
        )

    return RepositoryStructure(
        root=str(root),
        tree=tree,
        files=files,
        ignored_directories=sorted(IGNORED_DIRECTORIES),
    )


def read_repository_file(repo_path: str | Path, relative_file: str, max_bytes: int = 200_000) -> str:
    root = resolve_repo_root(repo_path)
    file_path = safe_resolve(root, relative_file)
    if not file_path.exists() or not file_path.is_file():
        raise RepositoryAccessError(f"File does not exist: {relative_file}")
    if is_ignored(Path(relative_file)):
        raise RepositoryAccessError(f"File is inside an ignored directory: {relative_file}")
    data = file_path.read_bytes()
    if len(data) > max_bytes:
        data = data[:max_bytes]
    return data.decode("utf-8", errors="replace")


def search_repository(repo_path: str | Path, keyword: str, max_results: int = 50) -> list[dict[str, object]]:
    if not keyword:
        return []
    root = resolve_repo_root(repo_path)
    results: list[dict[str, object]] = []
    for file in list_repository(root).files:
        if file.language not in {"python", "markdown", "text", "toml", "yaml", "json", "ini", "config"}:
            continue
        try:
            content = read_repository_file(root, file.path)
        except RepositoryAccessError:
            continue
        for line_number, line in enumerate(content.splitlines(), start=1):
            if keyword.lower() in line.lower():
                results.append({"file": file.path, "line": line_number, "text": line.strip()})
                if len(results) >= max_results:
                    return results
    return results
