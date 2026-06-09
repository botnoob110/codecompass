# Claude Agent SDK Requirements

## Purpose

This document defines the mandatory requirements for using the Claude Agent SDK in this project.

The goal of this assignment is to demonstrate agentic AI engineering using the Claude Agent SDK—not raw Claude API calls.

---

# Critical Rule

## Use the Claude Agent SDK as the foundation of the entire system.

The SDK should provide:

* Agent loop
* Tool execution
* Context management
* Orchestration
* Subagents

Do not manually recreate these capabilities.

---

# Forbidden Implementations

The following approaches are NOT allowed:

### Raw API loops

Example:

```python
while True:
    response = client.messages.create(...)
```

### Custom orchestration around direct API calls

Example:

```python
response = anthropic.messages.create(...)
```

followed by manually parsing tool calls.

### Fake agents

Examples:

* Giant prompts pretending to be multiple agents
* A single monolithic class with all responsibilities
* Manual context handling

---

# Required Approach

The project must be built using the Claude Agent SDK.

The SDK should handle:

* conversation loops
* tool execution
* context propagation
* subagent coordination

---

# Before Writing Any Code

Before implementation begins:

1. Read the official Claude Agent SDK documentation.
2. Study the latest Python examples.
3. Verify imports and APIs.
4. Follow documented SDK patterns.
5. Never assume class names or method names.

Always prefer official documentation over assumptions.

---

# SDK Usage Principles

Prefer:

* Agent SDK orchestration
* Tool calling
* Multiple agents
* Structured outputs
* Context sharing

Avoid:

* Raw Claude API calls
* Manual loops
* Massive prompts
* Giant files

---

# Multi-Agent Architecture

Implement specialized agents.

## Main Coordinator Agent

Responsibilities:

* Receive repository path
* Coordinate subagents
* Combine outputs
* Produce final documentation

The coordinator should not perform all tasks itself.

---

## Repository Scanner Agent

Responsibilities:

* Traverse directories
* Ignore unnecessary folders
* Build repository structure

---

## Technology Detector Agent

Responsibilities:

* Detect frameworks
* Detect libraries
* Extract project metadata

---

## Dependency Analyzer Agent

Responsibilities:

* Parse Python AST
* Extract imports
* Build dependency graph

---

## Architecture Agent

Responsibilities:

* Generate architecture.md

---

## Flow Agent

Responsibilities:

* Generate call_flow.md

---

## Beginner Assistant Agent

Responsibilities:

* Generate onboarding documents
* Generate beginner questions
* Recommend learning order

---

# Tool Design Requirements

Repository capabilities should be exposed through tools.

Examples:

### list_directory()

Returns repository tree.

---

### read_file()

Returns file contents.

---

### search_keyword()

Searches files.

---

### parse_python_ast()

Uses:

```python
ast.parse()
```

---

### extract_imports()

Returns import relationships.

---

# Tool Usage Rule

Agents should call tools instead of embedding repository logic directly inside prompts.

Bad:

"Imagine the repository structure."

Good:

Call:

```python
list_directory()
```

and reason from real outputs.

---

# Context Sharing

Subagents should exchange structured information rather than raw text whenever possible.

Examples:

Repository Scanner Agent:

```python
RepositoryStructure
```

↓

Technology Detector Agent:

```python
ProjectMetadata
```

↓

Dependency Analyzer Agent:

```python
DependencyGraph
```

↓

Architecture Agent

↓

Markdown Outputs

---

# Output Format

Prefer typed models and structured outputs.

Use:

* Pydantic models
* Dataclasses
* Typed dictionaries

Avoid returning unstructured strings whenever possible.

---

# Hallucination Prevention

Never generate:

* nonexistent files
* nonexistent classes
* nonexistent APIs
* nonexistent frameworks

All outputs must be grounded in repository evidence.

---

# Engineering Standards

Code should be:

* modular
* readable
* typed
* reusable
* maintainable

Avoid:

* giant files
* duplicated logic
* business logic inside prompts

Prefer:

* separation of concerns
* small modules
* clear responsibilities

---

# Project Structure

```text
codecompass_ai/

agents/
tools/
models/
evaluation/
optimizer/
output/

main.py
README.md
```

---

# Documentation Requirement

The README must clearly explain:

1. Why the Claude Agent SDK was used.
2. Agent architecture.
3. Tool architecture.
4. Evaluation methodology.
5. Optimization methodology.
6. Before and after metrics.
7. How to run the project.

---

# Success Condition

A reviewer should immediately recognize that:

1. The project uses the Claude Agent SDK.
2. Multiple agents collaborate.
3. Tools are actively used.
4. Evaluation is measurable.
5. Optimization improves results.
6. The architecture is production quality.
