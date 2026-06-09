"""Typed models shared by analyzers, agents, docs, and metrics."""

from __future__ import annotations

from enum import Enum
from pathlib import Path

from pydantic import BaseModel, Field


class AnalysisMode(str, Enum):
    """Available analysis strategies."""

    BASELINE = "baseline"
    OPTIMIZED = "optimized"


class FileInfo(BaseModel):
    """A file discovered in the target repository."""

    path: str
    language: str
    line_count: int = 0
    size_bytes: int = 0


class RepositoryStructure(BaseModel):
    """Repository tree and file inventory."""

    root: str
    tree: list[str] = Field(default_factory=list)
    files: list[FileInfo] = Field(default_factory=list)
    ignored_directories: list[str] = Field(default_factory=list)

    @property
    def python_files(self) -> list[FileInfo]:
        return [file for file in self.files if file.language == "python"]


class ImportReference(BaseModel):
    """An import statement extracted from a Python file."""

    file: str
    module: str
    name: str | None = None
    level: int = 0


class SymbolReference(BaseModel):
    """Class or function symbol discovered with AST."""

    file: str
    name: str
    kind: str
    line: int
    end_line: int | None = None
    decorators: list[str] = Field(default_factory=list)


class ApiEndpoint(BaseModel):
    """HTTP endpoint discovered in framework route decorators."""

    file: str
    method: str
    path: str
    handler: str
    line: int
    framework: str


class DependencyGraph(BaseModel):
    """AST-derived imports, symbols, routes, and module relationships."""

    imports: list[ImportReference] = Field(default_factory=list)
    symbols: list[SymbolReference] = Field(default_factory=list)
    endpoints: list[ApiEndpoint] = Field(default_factory=list)
    dependencies: dict[str, list[str]] = Field(default_factory=dict)
    circular_imports: list[list[str]] = Field(default_factory=list)


class ProjectMetadata(BaseModel):
    """Grounded project metadata."""

    frameworks: list[str] = Field(default_factory=list)
    libraries: list[str] = Field(default_factory=list)
    package_files: list[str] = Field(default_factory=list)
    entry_points: list[str] = Field(default_factory=list)
    external_services: list[str] = Field(default_factory=list)


class CodeSmell(BaseModel):
    """A concrete code smell supported by source evidence."""

    file: str
    smell_type: str
    detail: str
    line: int | None = None


class DocumentationBundle(BaseModel):
    """All generated markdown documents."""

    architecture: str
    call_flow: str
    important_files: str
    where_to_start: str
    beginner_questions: str
    dependencies: str
    api_summary: str
    glossary: str
    code_smells: str
    project_summary: str

    def documents(self) -> dict[str, str]:
        return {
            "architecture.md": self.architecture,
            "call_flow.md": self.call_flow,
            "important_files.md": self.important_files,
            "where_to_start.md": self.where_to_start,
            "beginner_questions.md": self.beginner_questions,
            "dependencies.md": self.dependencies,
            "api_summary.md": self.api_summary,
            "glossary.md": self.glossary,
            "code_smells.md": self.code_smells,
            "project_summary.md": self.project_summary,
        }


class EvaluationMetrics(BaseModel):
    """Measurable evaluation results."""

    important_file_accuracy: float
    api_detection_accuracy: float
    hallucination_rate: float
    beginner_helpfulness_score: float
    architecture_completeness_score: float
    repositories_evaluated: int


class AnalysisResult(BaseModel):
    """Complete repository analysis result."""

    repository: RepositoryStructure
    metadata: ProjectMetadata
    graph: DependencyGraph
    code_smells: list[CodeSmell] = Field(default_factory=list)
    docs: DocumentationBundle | None = None
    mode: AnalysisMode = AnalysisMode.OPTIMIZED


def relative_path(root: Path, path: Path) -> str:
    """Return a stable POSIX-style path relative to root."""

    return path.relative_to(root).as_posix()
