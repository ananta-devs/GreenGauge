# Implementation Plan & Phase Gates

## 1. Phased Development Roadmap

### PHASE 0: Foundation, Architecture & Technical Feasibility (Completed)
- Inspect environment (Windows 11, Intel Core i5 12th Gen, Python 3.11).
- Resolve package compatibility conflicts between CodeCarbon 3.3.3 and eco2AI 0.3.12 (pinning pandas 2.1.4 and setuptools 69.5.1).
- Create comprehensive documentation in `/docs`, system architecture, and ADRs.
- Initialize reproducible dependency manifests (`requirements.txt`, `pyproject.toml`).

### PHASE 1: Backend Measurement Prototype & Hardware Validation (Active)
- **Task 1:** Hardware detection script verifying CPU, RAM, GPU, and Windows EMI / RAPL interfaces.
- **Task 2:** Reusable CodeCarbon Adapter supporting machine and process tracking modes.
- **Task 3:** Reusable eco2AI Adapter supporting TDP/utilization tracking and carbon lookup.
- **Task 4:** Multi-process tree monitoring engine with `(PID, create_time)` identity and dynamic child discovery.
- **Task 5:** Task Attribution Engine implementing interval-based proportional CPU and RAM allocation.
- **Task 6:** Controlled sample workloads (CPU compute, numpy matrix operations, multi-process tree, ML training).
- **Task 7:** Measurement engine comparison and automated test suite.
- **Task 8:** Phase 1 Validation Report (`PHASE_1_MEASUREMENT_VALIDATION_REPORT.md`).
- **Gate:** Stop at Phase 1 acceptance gate for review before proceeding to Phase 2.

### PHASE 2: Core Backend Services & API (Post Phase 1 Acceptance)
- FastAPI application implementation with REST endpoints.
- SQLite database integration with SQLAlchemy models and migrations.
- Task management, session lifecycle, and live WebSocket/polling telemetry.
- Full API integration tests.

### PHASE 3: Frontend Web Dashboard
- React + TypeScript + Vite + Tailwind CSS dashboard.
- Process selection modal with live search and process tree visualization.
- Real-time active tracking screen with live energy/emissions gauges.
- Completed task report view with export controls.

### PHASE 4: Analytics, Green Score & Insights
- Workload comparison engine.
- Configurable Green Score algorithm.
- Rule-based algorithmic optimization suggestions.

### PHASE 5: End-to-End Hardening & Academic Delivery
- Stress testing, edge case verification, final documentation, and demo packaging.
