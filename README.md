# CodeCompass AI

CodeCompass AI is a production-quality agentic onboarding system for unfamiliar Python repositories. It scans a local codebase, grounds analysis in real files and AST evidence, and generates onboarding documentation for new developers.

The project is intentionally built around the Claude Agent SDK. It uses SDK `query()`, `ClaudeAgentOptions`, programmatic `AgentDefinition` subagents, `@tool`, and an in-process MCP server created with `create_sdk_mcp_server`. The deterministic analyzer and evaluation harness share the same repository tooling used by the SDK path, which keeps tests measurable without requiring live model calls.

## Architecture

The system has three layers:

- Repository tools: safe directory listing, file reads, keyword search, `ast.parse()` parsing, and AST import extraction.
- Analysis models: Pydantic contracts for repository structure, metadata, dependency graph, API endpoints, code smells, docs, and metrics.
- Agents and orchestration: one coordinator plus six specialized agents for scanning, technology detection, dependency analysis, architecture docs, flow docs, and beginner onboarding.

The live SDK coordinator is read-only. It can call `mcp__repo__list_directory`, `mcp__repo__read_file`, `mcp__repo__search_keyword`, `mcp__repo__parse_python_ast`, `mcp__repo__extract_imports`, and the SDK `Agent` tool for subagent delegation.

## Agents

- Main Coordinator Agent: coordinates subagents and combines findings.
- Repository Scanner Agent: builds the repository tree while enforcing ignored folders.
- Technology Detector Agent: detects FastAPI, Flask, Django, Streamlit, LangChain, LangGraph, and SQLAlchemy from imports and files only.
- Dependency Analyzer Agent: uses Python AST to extract imports, symbols, decorators, endpoints, dependencies, cycles, and code smells.
- Architecture Agent: generates `architecture.md`.
- Flow Agent: generates `call_flow.md` and `api_summary.md`.
- Beginner Assistant Agent: generates `where_to_start.md` and `beginner_questions.md`.

## Tools

Required SDK tools are implemented in `codecompass_ai/tools/`:

- `list_directory()`
- `read_file()`
- `search_keyword()`
- `parse_python_ast()`
- `extract_imports()`

Ignored folders are never scanned: `.git`, `venv`, `.venv`, `node_modules`, `__pycache__`, `dist`, `build`, `.env`, and `migrations`.

## Outputs

Running the analyzer writes:

- `architecture.md`
- `call_flow.md`
- `important_files.md`
- `where_to_start.md`
- `beginner_questions.md`
- `dependencies.md`
- `api_summary.md`
- `glossary.md`
- `code_smells.md`
- `project_summary.md`

Generated documentation follows a strict hallucination rule: referenced files must exist in the scanned repository.

## Evaluation

The evaluation harness lives in `codecompass_ai/evaluation/` and uses synthetic Python repositories under `tests/fixtures/`.

Metrics are measurable:

- Important file accuracy: `correct_files_found / expected_files`
- API detection accuracy: `correct_endpoints / expected_endpoints`
- Hallucination rate: `nonexistent_files_referenced / total_files_referenced`
- Beginner helpfulness score: 1-5
- Architecture completeness score: 1-5

Current bundled fixture results:

| Metric | Baseline | Optimized |
|---|---:|---:|
| Important File Accuracy | 100.0% | 100.0% |
| API Detection Accuracy | 83.3% | 100.0% |
| Hallucination Rate | 0.0% | 0.0% |
| Beginner Helpfulness Score | 5.00 | 5.00 |
| Architecture Completeness Score | 3.33 | 4.33 |

## Optimizer

The optimizer runs a baseline and optimized pass, then writes:

- `baseline_metrics.json`
- `optimized_metrics.json`
- `improvement_report.md`

Baseline mode uses simple retrieval: root-level API detection and no dependency graph context. Optimized mode adds nested route discovery, AST dependency tracing, import graph traversal, and richer context selection.

## How To Run

Create or use the existing venv, then install dependencies:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Generate docs deterministically:

```powershell
.\venv\Scripts\python.exe main.py --repo tests/fixtures/fastapi_sample --output output --mode optimized
```

Run the live Claude Agent SDK coordinator before writing docs:

```powershell
$env:ANTHROPIC_API_KEY = "your-api-key"
.\venv\Scripts\python.exe main.py --repo tests/fixtures/fastapi_sample --output output --mode optimized --use-sdk
```

Run evaluation:

```powershell
.\venv\Scripts\python.exe main.py --run-evaluation
```

Run optimizer:

```powershell
.\venv\Scripts\python.exe main.py --run-optimizer
```

Run tests:

```powershell
.\venv\Scripts\python.exe -m pytest
```

## Constraints

Phase 1 supports Python repositories only. The code is structured so future language support can be added through new analyzers without changing the public CLI or metrics model.
