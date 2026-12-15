# Changelog

All notable changes to GreenGauge are documented in this file.

## [0.2.0] - Phase 2 & 3: Full Stack Implementation & Production Release (2026-11-29)

### Added
- **Core Backend Architecture (Phase 2):**
  - Implemented SQLAlchemy persistence layer with SQLite database (`data/greengauge.db`).
  - Added models: `TaskModel`, `TrackingSessionModel`, `ProcessMembershipModel`, `ProcessMetricModel`, `EnergyMeasurementModel`, and `AttributionResultModel`.
  - Implemented `SessionManager` running background measurement and process sampling thread independent of browser connection.
  - Implemented FastAPI REST API routes: `/api/health`, `/api/hardware`, `/api/processes`, `/api/tasks`, `/api/sessions`, `/api/analytics`.
  - Added export service supporting JSON, CSV, and Markdown session reports.
- **React + TypeScript Frontend (Phase 3):**
  - Scaffolded modern React 18/19 + TypeScript + Vite web client in `frontend/`.
  - Implemented Tailwind CSS styling with Lucide icons and Recharts data visualizations.
  - Created interactive pages: `DashboardPage`, `TasksPage` (with live searchable process picker), `ActiveTrackingPage` (real-time telemetry and stop control), `ReportPage` (complete epistemic attribution breakdown), `HistoryPage`, `ComparePage`, `HardwarePage`, and `SettingsPage`.
  - Integrated Vite proxy for local development and embedded static serving of `frontend/dist` in FastAPI for single-command production launch.
- **Analytics & Green Score (Phase 4):**
  - Added logarithmic Green Score algorithm (0–100) normalized to 1.0 mWh baseline.
  - Added comparative workload analytics and rule-based green computing recommendations.
- **Automated Verification (Phase 5):**
  - Added comprehensive API integration test suite (`backend/tests/integration/test_api.py`).
  - Verified 52 automated tests with 100% pass rate.

---

## [0.1.3] - Third-Stage Adversarial Review, Hardware Detection & Lifecycle Hardening (2026-11-29)

### Fixed & Enhanced
- **Process Scope Management & Filtering:** Implemented `remove_process(pid)` and `exclude_process(pid, exclude_descendants=True)` in `TaskMembershipManager`.
- **Dynamic Root Addition Child Baseline Correction:** Pre-existing children now compare their creation time against their root's attachment time, preserving their pre-attachment CPU baseline.
- **Real Background Polling in ProcessEventListener:** Replaced stub with active background polling thread utilizing `psutil`.
- **CSV / DataFrame 'N/A' Parsing Hardening:** Implemented `safe_float(val, default=0.0)` across `CodeCarbonAdapter` and `Eco2AIAdapter`.
- **Hardware Profile & Integrated GPU Detection:** Enhanced `HardwareDetector` to detect CPU `manufacturer`, `codecarbon_version`, and `eco2ai_version`, and integrated graphics via `Win32_VideoController`.
- **Attribution Engine Drift & Enclosure Protection:** Updated `TaskAttributionEngine` to prevent cumulative tick-rounding drift and ensure host CPU enclosure.
- **Test Suite Expansion:** Added 6 new automated tests, bringing test count to 46 tests.

---

## [0.1.2] - Second-Stage Adversarial Review & Core Fixes (2026-11-29)

### Fixed
- **Child-Process Lifespan Baseline Subtraction:** Fixed `TaskMembershipManager` baseline calculation for post-start children.
- **CodeCarbon Fallback Component Recovery:** Added extraction of `_total_cpu_energy`, `_total_ram_energy`, and `_total_gpu_energy`.
- **Decoupled Host CPU Fallback:** Decoupled fallback logic from zero task CPU condition.
- **Process Event Infrastructure:** Probed Windows ETW kernel trace accessibility with psutil fallback.
- **Hardware Smoke Test Suite:** Added physical workstation smoke tests.

---

## [0.1.1] - Code Review & Measurement Rigor Hardening (2026-11-29)

### Fixed
- **Process Lifetime CPU vs Task CPU Attribution:** Added `baseline_cpu_user_sec` and `baseline_cpu_sys_sec`.
- **Dynamic Root Process Addition:** Prevented CPU delta spikes on dynamic attachment.
- **CPU Allocator Epistemic Inconsistency:** Handled zero/unsupported energy inputs cleanly.
- **CodeCarbon Modern API:** Used `output_methods=[OutputMethod.CSV]`.

---

## [0.1.0] - Phase 0 & Phase 1 Implementation (2026-11-29)

### Added
- Complete documentation suite in `/docs`.
- Verified reproducible Python 3.11 virtual environment.
- Resolved dependency pins (`pandas==2.1.4`, `setuptools==69.5.1`).
- Implemented core measurement adapters, process discovery, and attribution engine.
- Authored Phase 1 Measurement Validation Report.
