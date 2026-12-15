# Viva Preparation — GreenGauge (MAKAUT MCA 3rd Sem Minor Project)

## 1. Project Objective
To build a local-first platform that measures and attributes host energy consumption (kWh) and CO₂ emissions (gCO₂e) to specific OS tasks/processes, making software energy footprint visible to developers.

## 2. Problem Statement
Existing tools like CodeCarbon and eco2AI measure whole-machine or script-level energy, making it difficult to attribute energy to specific background applications or multi-process tasks.

## 3. Technology Stack
- **Backend:** Python, FastAPI, SQLAlchemy, SQLite, `psutil`, CodeCarbon, eco2AI.
- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS, Recharts.

## 4. Key Workflow
1. User selects a running process or defines a task in the React UI.
2. `SessionManager` starts a measurement adapter (`CodeCarbon` or `eco2AI`) and a `ProcessSampler` thread.
3. On stop, `TaskAttributionEngine` allocates host energy across CPU, RAM, and GPU shares and computes CO₂e using `CarbonIntensityService`.
4. Results are stored in SQLite (`data/greengauge.db`) and rendered in Dashboard, History, Compare, and Report views.

## 5. Why SQLite + FastAPI?
SQLite requires zero external database server setup, keeping the project portable and local-first, while FastAPI provides automatic OpenAPI docs (`/docs`) and Pydantic validation.
