# Codebase Analysis — GreenGauge

**Date:** 2026-12-15  
**Scope:** Full-stack analysis of `backend/` and `frontend/` for MAKAUT MCA 3rd Semester Minor Project.

## 1. Application Overview
GreenGauge is a local-first task-specific energy consumption and CO₂ emission tracking platform. It monitors host hardware (CPU, RAM, GPU) and OS process trees, attributes host-level energy measurements (via CodeCarbon or eco2AI) to specific tracked tasks, and presents live telemetry, session history, comparisons, and exportable reports in a React + TypeScript dashboard.

## 2. Technology Stack
- **Backend:** Python 3, FastAPI, Uvicorn, SQLAlchemy (SQLite at `data/greengauge.db`), Pydantic v2, `psutil`, `codecarbon`, `eco2ai`, `pynvml`, `py-cpuinfo`, `pandas`, `numpy`.
- **Frontend:** React 19, TypeScript, Vite 8, Tailwind CSS v4, Recharts, Lucide React.

## 3. Architecture & Data Flow
1. **Frontend (`frontend/src/pages/`):** Communicates with `/api/*` via `frontend/src/services/api.ts`.
2. **API Layer (`backend/src/greengauge/api/routes/`):**
   - `system.py`: `/api/health`, `/api/hardware`, `/api/processes`
   - `tasks.py`: `/api/tasks` CRUD
   - `sessions.py`: session start/stop/live/report/export
   - `analytics.py`: `/api/analytics/summary`, `/api/analytics/compare`
3. **Core Services (`backend/src/greengauge/`):**
   - `tasks/session_manager.py`: Orchestrates measurement adapters, process sampling, and attribution.
   - `measurement/`: `codecarbon_adapter.py`, `eco2ai_adapter.py`, `engine_selector.py`.
   - `processes/`: `process_discovery.py`, `process_tree.py`, `process_sampler.py`, `membership_manager.py`, `process_events.py`.
   - `attribution.py`: CPU, RAM, and GPU allocators + `TaskAttributionEngine`.
   - `carbon.py`: Regional grid carbon intensity (`708.2 gCO₂e/kWh` India CEA baseline) & emissions calculation.
   - `monitoring.py`: Hardware detection and CPU/RAM/GPU snapshots.
   - `analytics.py` & `reporting.py`: Session analytics, comparisons, and CSV/JSON/Markdown exports.
4. **Storage (`backend/src/greengauge/storage/`):** SQLAlchemy ORM models (`models.py`), SQLite engine (`database.py`), and `session_repo.py`.

## 4. Identified Issues
1. **Over-fragmented backend modules:** 19 small single-class/single-function files across `analytics/`, `carbon/`, `monitoring/`, `attribution/`, and `reporting/` made navigation unnecessarily complex for a minor project.
2. **Unused CLI scripts & test artifacts:** `backend/scripts/` (`detect_hardware.py`, `qa_workload.py`, `test_*.py`), `backend/tests/`, `backend/results/`, and `exports/` cluttered the repository.
3. **Import-time side effects:** `config.py` created `backend/results/*` directories on module import, even when unused.
4. **Silent exception handling:** `main.py` swallowed startup cleanup exceptions with `except Exception: pass`.
5. **Unused dependencies:** `scikit-learn` and `pytest` remained in `backend/requirements.txt` without being used by the application.
