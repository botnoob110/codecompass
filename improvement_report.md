# Improvement Report

The baseline uses simple retrieval: root-level API detection and no dependency graph context.
The optimized version adds AST dependency tracing, import graph traversal, nested route discovery, and richer context selection.

| Metric | Before | After |
|---|---:|---:|
| Important File Accuracy | 100.0% | 100.0% |
| API Detection Accuracy | 83.3% | 100.0% |
| Hallucination Rate | 0.0% | 0.0% |
| Beginner Helpfulness Score | 5.00 | 5.00 |
| Architecture Completeness Score | 3.33 | 4.33 |
