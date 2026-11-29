# ADR-001: Local-First Modular Monolith Architecture

## Status
Accepted

## Context
GreenGauge is designed to monitor processes and energy consumption on a user's local workstation. The architecture must run with minimal latency, require no external cloud services, and allow independent evolution of the measurement layer, process monitoring, backend services, and frontend presentation.

## Decision
Adopt a local-first modular monolithic architecture consisting of:
1. Python-based local core backend with FastAPI.
2. Independent modular subsystems: `monitoring`, `processes`, `measurement`, `attribution`, `carbon`, `reporting`.
3. Standalone React + TypeScript web dashboard binding exclusively to `127.0.0.1`.
4. Embedded SQLite relational storage.

## Consequences
- Zero cloud operational dependencies.
- Simple deployment and debugging on Windows 11.
- Clear module boundaries prevent circular dependencies.
