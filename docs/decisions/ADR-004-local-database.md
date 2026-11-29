# ADR-004: Local SQLite Database and Provenance Storage

## Status
Accepted

## Context
GreenGauge requires persistent storage for tasks, tracking sessions, process hierarchies, raw engine outputs, and attribution results. The system must operate without requiring a running database server daemon (e.g. PostgreSQL/MySQL).

## Decision
1. Use SQLite as the local embedded database engine.
2. Structure storage into normalized relational tables using SQLAlchemy.
3. Preserve raw library CSV outputs verbatim alongside normalized attribution records to ensure academic auditability.

## Consequences
- Zero configuration, zero external service dependencies.
- Full offline reliability.
- Raw data preservation guarantees measurement provenance.
