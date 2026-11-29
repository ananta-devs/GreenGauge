# GreenGauge: Task-Specific Energy Consumption and CO₂ Emission Tracking Platform

**Academic Project Title:** CO₂ Emission and Energy Consumption Tracker  
**Project Type:** MCA Minor Project — Green Computing / Green AI  
**Primary Platform:** Windows 11 (Intel Core i5 12th Gen baseline)  
**Primary Language:** Python (Backend), React + TypeScript (Frontend)  
**Measurement Libraries:** CodeCarbon, eco2AI  

---

## 1. Overview
GreenGauge is an academic and developer-oriented platform designed to measure and estimate the environmental footprint (energy consumption in kWh and carbon dioxide equivalent emissions in gCO₂e/kgCO₂e) of user-defined, multi-process computing workloads on local workstations.

Unlike whole-system monitors that capture all background operating system activity, and unlike isolated ML benchmark scripts that only measure code executed within a single Python thread, GreenGauge introduces a **Task Attribution Engine**. This engine maps logical user tasks—comprising one or more arbitrary, externally running process roots and their dynamic process trees—to hardware and library-level energy telemetry collected via CodeCarbon and eco2AI.

---

## 2. Architecture & Design Principles
- **Documentation-First:** Comprehensive system specifications, ADRs, and methodology documentation are maintained in `/docs`.
- **Epistemic Honesty:** Distinguishes hardware-reported sensor readings (e.g. Windows EMI / RAPL), empirical library estimations, and proportional process-attribution models.
- **Mutual Exclusivity:** Measurement engines (CodeCarbon vs eco2AI) are executed independently to avoid hardware counter contention and double-counting.
- **Robust Process Identity:** Tracks processes using `(PID, create_time)` pairs to prevent collisions caused by Windows PID recycling.

---

## 3. Directory Layout
```text
GreenGauge/
├── docs/                 # Complete architecture, ADRs, methodology, and phase reports
├── backend/
│   ├── src/greengauge/   # Core backend modules (monitoring, processes, measurement, attribution, carbon)
│   ├── scripts/          # Standalone verification, detection, and benchmark workloads
│   ├── tests/            # Unit, integration, and hardware test suites
│   ├── results/          # Preserved experimental outputs and raw CSVs
│   ├── requirements.txt  # Verified reproducible dependencies
│   └── pyproject.toml    # Python project configuration
├── frontend/             # React + TypeScript frontend (Phase 3)
└── README.md
```

---

## 4. Setup & Running (Phase 1)
```powershell
# Create virtual environment with Python 3.11
uv venv .venv --python 3.11

# Install reproducible dependencies
uv pip install --python .\.venv\Scripts\python.exe -r backend/requirements.txt

# Run hardware detection
.\.venv\Scripts\python.exe backend/scripts/detect_hardware.py

# Run test suite
.\.venv\Scripts\pytest backend/tests -v
```
