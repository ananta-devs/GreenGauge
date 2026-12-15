# System Architecture — GreenGauge

## High-Level Architecture
GreenGauge follows a local-first, 3-tier architecture running on `localhost`:

1. **Presentation Tier (`frontend/`):**
   - React 19 + TypeScript + Vite SPA.
   - Pages: `DashboardPage`, `TasksPage`, `ActiveTrackingPage`, `HistoryPage`, `ComparePage`, `ReportPage`.
   - Communicates with the backend via REST (`/api/*`).
2. **Application & Service Tier (`backend/src/greengauge/`):**
   - **FastAPI (`main.py`, `api/routes/`):** Exposes REST endpoints for hardware info, process listing, task management, session lifecycle, analytics, and report exports.
   - **Session Orchestration (`tasks/session_manager.py`):** Coordinates measurement engines (`measurement/`), process tree sampling (`processes/`), and energy attribution (`attribution.py`).
   - **Carbon & Reporting (`carbon.py`, `reporting.py`, `analytics.py`):** Converts energy (kWh) to CO₂e using regional grid intensity and generates CSV/JSON/Markdown reports.
3. **Persistence Tier (`storage/`):**
   - SQLite database (`data/greengauge.db`) managed via SQLAlchemy ORM (`models.py`, `database.py`, `repositories/session_repo.py`).
