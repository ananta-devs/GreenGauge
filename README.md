# GreenGauge: Task-Specific Energy Consumption and CO₂ Emission Tracking Platform

**Academic Project Title:** CO₂ Emission and Energy Consumption Tracker  
**Project Type:** MCA Minor Project — Green Computing / Green AI  
**Primary Platform:** Windows 11 (Intel Core i5 12th Gen baseline)  
**Primary Language:** Python (Backend), React + TypeScript (Frontend)  
**Measurement Libraries:** CodeCarbon, eco2AI  
**Storage & Framework:** SQLite, SQLAlchemy, FastAPI, Vite, Tailwind CSS, Recharts  

---

## 1. Overview
GreenGauge is an academic and developer-oriented platform designed to measure and estimate the environmental footprint (energy consumption in kWh and carbon dioxide equivalent emissions in gCO₂e/kgCO₂e) of user-defined, multi-process computing workloads on local workstations.

Unlike whole-system monitors that capture all background operating system activity, and unlike isolated ML benchmark scripts that only measure code executed within a single Python thread, GreenGauge introduces a **Task Attribution Engine**. This engine maps logical user tasks—comprising one or more arbitrary, externally running process roots and their dynamic process trees—to hardware and library-level energy telemetry collected via CodeCarbon and eco2AI.

---

## 2. Architecture & Design Principles
- **Documentation-First:** Comprehensive system specifications, ADRs, and methodology documentation are maintained in `/docs`.
- **Epistemic Honesty:** Distinguishes hardware-reported sensor readings (e.g. Windows EMI / RAPL), empirical library estimations, and proportional process-attribution models. Metrics that cannot be measured (e.g. integrated GPU power) are explicitly marked as unsupported or unallocated, never fabricated.
- **Mutual Exclusivity:** Measurement engines (CodeCarbon vs eco2AI) are executed independently to avoid hardware counter contention and double-counting.
- **Robust Process Identity:** Tracks processes using `(PID, create_time)` pairs to prevent collisions caused by Windows PID recycling.
- **Local-First & Data Sovereignty:** Binds strictly to `127.0.0.1`. No telemetry leaves the local machine.

---

## 3. Directory Layout
```text
GreenGauge/
├── docs/                 # Complete architecture, ADRs, methodology, and phase reports
├── backend/
│   ├── src/greengauge/   # Core backend modules
│   │   ├── api/          # FastAPI routers and Pydantic schemas
│   │   ├── attribution/  # Task attribution engine (CPU, RAM, GPU allocators)
│   │   ├── carbon/       # Regional carbon intensity database & emissions calculators
│   │   ├── measurement/  # CodeCarbon & eco2AI adapters with mutual exclusion
│   │   ├── monitoring/   # Host hardware detector & resource monitors
│   │   ├── processes/    # Process discovery, tree hierarchy & sampler
│   │   ├── storage/      # SQLAlchemy SQLite database models & repositories
│   │   ├── tasks/        # Active session manager running background thread
│   │   ├── analytics/    # Multi-session comparison & Green Score service
│   │   └── main.py       # FastAPI application entry point
│   ├── scripts/          # Standalone verification, detection, and benchmark workloads
│   ├── tests/            # Unit, integration, and hardware test suites (52 passing tests)
│   ├── results/          # Preserved experimental outputs and raw CSVs
│   ├── requirements.txt  # Verified reproducible dependencies
│   └── pyproject.toml    # Python project configuration
├── frontend/             # React + TypeScript + Vite + Tailwind frontend
│   ├── src/
│   │   ├── components/   # Navbar, Sidebar, shared UI
│   │   ├── pages/        # Dashboard, Tasks, Active, Report, History, Compare, Hardware, Settings
│   │   ├── services/     # REST API client
│   │   └── types/        # TypeScript interfaces matching backend schemas
│   └── dist/             # Production build (served directly by FastAPI at http://127.0.0.1:8000)
└── README.md
```

---

## 4. Quick Start & Execution

### Option A: Run the Unified Full-Stack Application (Recommended)
FastAPI directly serves the compiled React frontend and the REST API simultaneously:
```powershell
# From workspace root
.\.venv\Scripts\python.exe -m uvicorn greengauge.main:app --host 127.0.0.1 --port 8000
```
Open your browser at:
- **Application Dashboard:** `http://127.0.0.1:8000`
- **Interactive OpenAPI Documentation:** `http://127.0.0.1:8000/docs`

### Option B: Frontend Development Mode (Hot Reload)
```powershell
# Terminal 1: Backend
.\.venv\Scripts\python.exe -m uvicorn greengauge.main:app --host 127.0.0.1 --port 8000

# Terminal 2: Vite Dev Server
cd frontend
npm run dev
# Vite runs at http://localhost:5173 with automatic proxying to /api
```

---

## 5. Running the Test Suite
GreenGauge includes 52 automated tests covering physical hardware smoke tests, FastAPI integration endpoints, pipeline flows, and attribution mathematics:
```powershell
cd d:\GreenGauge
.\.venv\Scripts\python.exe -m pytest backend/tests -v
```
**Verification status:** 52 passed, 0 failed.

---

## 6. Primary User Workflow
1. **Create a Task:** Define a logical workload (e.g., "Build GreenGauge", "Train Random Forest") with a category.
2. **Associate Processes:** Search running processes; select one or more process roots (e.g. `python.exe`, `Code.exe`, `WindowsTerminal.exe`). Child processes are automatically tracked.
3. **Start Tracking:** The backend initializes the selected measurement engine (CodeCarbon or eco2AI) and spawns a background resource sampling thread.
4. **Work Normally:** Develop, compile, or run scripts across any desktop applications.
5. **Stop & Report:** Stop tracking to finalize telemetry, calculate task-proportional CPU and RAM energy, apply the regional grid emission factor (e.g. India 708 gCO₂e/kWh), and review the complete attribution report.
6. **Compare & Optimize:** Select multiple sessions to visualize comparative energy/emissions bar charts and view rule-based green computing recommendations.
