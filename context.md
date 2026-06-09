# PROJECT SPECIFICATION

## Project Name

**CodeCompass AI — Multi-Agent Codebase Onboarding System**

---

## Assignment Goal

Build a production-quality agentic AI system that helps developers understand unfamiliar repositories.

The system should automatically analyze a local codebase and generate onboarding documentation for new team members.

This project is intended to demonstrate:

- Agentic workflows
- Multi-step reasoning
- Tool usage
- Subagent orchestration
- Evaluation design
- Optimization loops
- Measurable improvement

---

## CRITICAL REQUIREMENT

### ❌ DO NOT

- Build this project using raw Claude API calls.
- Manually implement your own agent loop.

### ✅ MUST Use

- Claude Agent SDK

### Reason

The Agent SDK already provides:

- Agent loops
- Tool execution
- Context management
- Orchestration
- Subagents

Submissions that simply wrap raw Claude API calls—even if technically correct—do not satisfy the assignment requirements.

**The Agent SDK must be the foundation of the system.**

---

## Success Criteria

The project must clearly demonstrate:

- [x] Tool usage
- [x] Multi-step reasoning
- [x] Multiple cooperating agents
- [x] Evaluation harness
- [x] Optimizer harness
- [x] Before/after metrics
- [x] Clean architecture
- [x] Readable code
- [x] Reproducible results
- [x] Clear README

---

## Input

Local repository path.

### Example

```python
"./sample_project"
```

---

## Output Folder

Generate:

```text
output/
│
├── architecture.md
├── call_flow.md
├── important_files.md
├── where_to_start.md
├── beginner_questions.md
├── dependencies.md
├── api_summary.md
├── glossary.md
├── code_smells.md
└── project_summary.md
```

---

## Supported Languages

### Phase 1

- Python only

### Future Support

Design the architecture so support can later be added for:

- JavaScript
- TypeScript
- Java
- Go

---

## Ignore Folders

Never scan:

```text
.git
venv
.venv
node_modules
__pycache__
dist
build
.env
migrations
```

# Multi-Agent Design

The system must contain specialized agents instead of one monolithic agent.

---

## Agent 1 — Repository Scanner Agent

### Responsibilities

- Traverse folders
- Filter ignored directories
- Build repository tree

### Output

```python
RepositoryStructure
```

---

## Agent 2 — Technology Detector Agent

### Detect

- FastAPI
- Flask
- Django
- Streamlit
- LangChain
- LangGraph
- SQLAlchemy

Detection must be based on actual imports and repository contents.

> Do not hallucinate frameworks.

### Output

```python
ProjectMetadata
```

---

## Agent 3 — Dependency Analyzer Agent

Use Python AST.

### Extract

- Imports
- Classes
- Functions
- Decorators

### Build

```python
dependency_graph
```

### Requirements

Do not rely on regex parsing.

Use:

```python
ast.parse()
```

## Agent 4 — Architecture Agent

### Generate

```text
architecture.md
```

### Include

- Project purpose
- Tech stack
- Module responsibilities
- External services
- Component relationships

> Only describe components that actually exist.

---

## Agent 5 — Flow Agent

### Generate

```text
call_flow.md
```

### Trace

```text
Request
↓
Router
↓
Service
↓
Repository
↓
Database
```

### Detect

```python
@app.get()
@app.post()
```

for FastAPI and Flask applications.

---

## Agent 6 — Beginner Assistant Agent

### Generate

```text
where_to_start.md
```

Provide a recommended learning order.

#### Example

1. main.py
2. config.py
3. routers
4. services
5. database layer

---

### Generate

```text
beginner_questions.md
```

#### Example

**Q:** Where is authentication implemented?

**A:** auth.py

> Only reference files that actually exist.

---

# Tools

Implement SDK tools.

## Required Tools

### `list_directory()`

Returns the repository tree.

---

### `read_file()`

Returns file contents.

---

### `search_keyword()`

Searches the repository.

---

### `parse_python_ast()`

Uses:

```python
ast.parse()
```

---

### `extract_imports()`

Returns import relationships.

# Hallucination Prevention Rules

Never mention:

- Nonexistent files
- Nonexistent classes
- Nonexistent APIs
- Nonexistent frameworks

All generated documentation must be grounded in repository evidence.

---

# Markdown Outputs

## architecture.md

Include:

- Overview
- Tech stack
- Components
- External integrations

---

## call_flow.md

Include:

- Request lifecycle
- Entry points
- Component interactions

---

## important_files.md

Create a table:

| File | Purpose |
|--------|---------|

Prioritize the following files when present:

- main.py
- app.py
- config.py
- database.py
- auth.py

---

## dependencies.md

Generate dependency relationships.

### Example

```text
auth.py
├── jwt_utils.py
├── database.py
└── config.py
```

---

## api_summary.md

Extract:

- HTTP method
- Endpoint
- Handler function

---

## glossary.md

Explain domain-specific concepts.

---

## code_smells.md

Detect the following issues:

### Large Files

**Threshold:** 500+ lines

### Large Functions

**Threshold:** 80+ lines

### Excessive Nesting

**Threshold:** 4+ levels

### Circular Imports

When detectable.

> Never invent code smells.

---

## project_summary.md

Include:

- Purpose
- Technologies
- Number of files
- Number of modules

# Evaluation Harness

Create:

```text
evaluation/
├── run_evaluation.py
├── metrics.py
└── test_cases.json
```

The evaluation system is mandatory.

Avoid subjective statements such as:

> "Looks good."

Everything should be measurable.

---

# Test Cases

Create multiple repositories or synthetic examples.

### Example Questions

- Where is authentication implemented?
- Where are routes defined?
- Which file initializes the app?
- Where does database connection happen?

Provide expected answers for each test case.

---

# Metrics

## Important File Accuracy

```python
correct_files_found / expected_files
```

---

## API Detection Accuracy

```python
correct_endpoints / expected_endpoints
```

---

## Hallucination Rate

```python
nonexistent_files_referenced / total_files_referenced
```

### Target

- Less than 5%

---

## Beginner Helpfulness Score

### Scale

1–5

### Criteria

- Clarity
- Usefulness
- Completeness

---

## Architecture Completeness Score

### Scale

1–5

### Measure

- Overview quality
- Component coverage
- Flow quality

---

# Optimizer Harness

Create:

```text
optimizer/
```

This component is mandatory.

The optimizer must use evaluation results to improve the system.

### Workflow

```text
Version 1
↓
Run evaluation
↓
Identify failures
↓
Improve retrieval and prompts
↓
Re-run evaluation
↓
Compare metrics
```

---

# Baseline Version

Store:

```text
baseline_metrics.json
```

Use:

- Simple retrieval only

# Optimization Ideas

Improve the system using:

1. Better prompts
2. Neighboring file expansion
3. AST dependency tracing
4. Import graph traversal
5. Smarter context selection

---

# Optimized Version

Store:

```text
optimized_metrics.json
```

Generate:

```text
improvement_report.md
```

### Example

| Metric | Before | After |
|----------|--------:|-------:|
| File Accuracy | 63% | 89% |
| Hallucination Rate | 12% | 2% |

The optimizer must demonstrably improve performance.

---

# README Requirement

`README.md` is mandatory.

It should explain:

1. Project motivation
2. Architecture
3. Agents
4. Tools
5. Evaluation design
6. Metrics
7. Optimizer strategy
8. Before/after results
9. How to run the project

A reviewer should understand the entire system by reading only the README.

---

# Project Structure

```text
codecompass_ai/

├── agents/
│   ├── repository_scanner.py
│   ├── tech_detector.py
│   ├── dependency_analyzer.py
│   ├── architecture_agent.py
│   ├── flow_agent.py
│   └── beginner_agent.py
│
├── tools/
│   ├── file_reader.py
│   ├── directory_tool.py
│   ├── search_tool.py
│   └── ast_tool.py
│
├── models/
│   └── schemas.py
│
├── evaluation/
│   ├── run_evaluation.py
│   ├── metrics.py
│   └── test_cases.json
│
├── optimizer/
│   └── optimize.py
│
├── output/
│
├── main.py
└── README.md
```

---

# Engineering Standards

Code must be:

- Modular
- Typed
- Readable
- Reusable
- Production quality

### Avoid

- Giant files
- Putting all logic inside `main.py`

### Prefer

- Pydantic models
- Clear separation of concerns
- Maintainable architecture

The reviewer should immediately recognize thoughtful software engineering practices.