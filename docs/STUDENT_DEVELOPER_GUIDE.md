# Student Developer Guide — GreenGauge

This guide explains the GreenGauge codebase in plain, practical terms so you can understand, run, debug, and defend every part of your MAKAUT MCA 3rd Semester Minor Project.

## 1. Directory Structure
- `backend/src/greengauge/`: FastAPI backend application.
  - `main.py`: FastAPI app entry point, CORS setup, SQLite initialization, and static frontend serving.
  - `config.py`: Central configuration (`GreenGaugeConfig` with default sampling interval, India CEA carbon intensity `708.2 gCO₂e/kWh`, and default engine `codecarbon`).
  - `api/routes/`: REST API endpoints (`system.py`, `tasks.py`, `sessions.py`, `analytics.py`).
  - `api/schemas/schemas.py`: Pydantic request/response models.
  - `tasks/session_manager.py`: Orchestrates a tracking session from start to stop.
  - `measurement/`: Wrappers for `codecarbon` and `eco2ai` (`base_adapter.py`, `codecarbon_adapter.py`, `eco2ai_adapter.py`, `engine_selector.py`).
  - `processes/`: OS process-tree discovery and periodic sampling (`psutil`).
  - `attribution.py`: Allocates host-level energy across CPU, RAM, and GPU shares for the tracked task.
  - `carbon.py`: Converts kWh to CO₂e (grams) using regional emission factors.
  - `monitoring.py`: Detects host CPU/RAM/GPU hardware and takes live snapshots.
  - `analytics.py` & `reporting.py`: Computes session summaries, comparisons, and CSV/JSON/Markdown exports.
  - `storage/`: SQLite database connection (`database.py`), ORM tables (`models.py`), and queries (`repositories/session_repo.py`).
- `frontend/src/`: React 19 + TypeScript + Vite dashboard.
  - `services/api.ts`: Centralized `fetch` wrapper for `/api/*`.
  - `pages/`: `DashboardPage`, `TasksPage`, `ActiveTrackingPage`, `HistoryPage`, `ComparePage`, `ReportPage`.
- `data/greengauge.db`: Local SQLite database file.
- `docs/`: Academic and technical documentation.

## 2. How to Run the Project
1. **Backend:**
   ```powershell
   cd D:\GreenGauge\backend
   D:\GreenGauge\.venv\Scripts\uvicorn.exe greengauge.main:app --host 127.0.0.1 --port 8000 --reload
   ```
2. **Frontend (dev mode):**
   ```powershell
   cd D:\GreenGauge\frontend
   npm run dev
   ```
3. **Production:** Build frontend (`npm run build` in `frontend/`), then start `uvicorn` — FastAPI automatically serves `frontend/dist/` at `http://127.0.0.1:8000/`.

## 3. Core Workflow (Start → Sample → Stop → Attribute)
1. User creates/selects a task and clicks **Start Tracking** in `TasksPage`.
2. `POST /api/tasks/{task_id}/sessions/start` invokes `SessionManager.start_session()`.
3. `SessionManager` starts the selected measurement adapter (`CodeCarbon` or `eco2AI`) and a background `ProcessSampler` thread.
4. While running, `ActiveTrackingPage` polls `GET /api/sessions/{id}/live`.
5. When stopped (`POST /api/sessions/{id}/stop`), `TaskAttributionEngine` combines host energy with process CPU/RAM/GPU shares, `CarbonIntensityService` computes CO₂e, and `session_repo.py` saves the result to SQLite.
