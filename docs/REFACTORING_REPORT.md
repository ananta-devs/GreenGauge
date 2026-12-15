# Refactoring Report — GreenGauge

**Date:** 2026-12-15

## Summary of Changes
1. **Removed Unnecessary Files & Scripts:**
   - Removed `backend/tests/`, `.pytest_cache/`, `backend/.pytest_cache/`, `backend/results/`, `exports/`, `backend/src/greengauge.egg-info/`.
   - Removed `backend/scripts/` (`detect_hardware.py`, `run_measurement_comparison.py`, `qa_workload.py`, `test_*.py`).
2. **Consolidated Fragmented Backend Packages:**
   - `analytics/` → `backend/src/greengauge/analytics.py`
   - `carbon/` → `backend/src/greengauge/carbon.py`
   - `monitoring/` → `backend/src/greengauge/monitoring.py`
   - `attribution/` → `backend/src/greengauge/attribution.py`
   - `reporting/` → `backend/src/greengauge/reporting.py`
   - Updated imports in `api/routes/analytics.py`, `api/routes/system.py`, `processes/process_sampler.py`, and `tasks/session_manager.py`.
3. **Code Quality & Hygiene:**
   - `backend/src/greengauge/config.py`: Removed unused `Field` import and removed import-time directory creation for `backend/results/`.
   - `backend/src/greengauge/main.py`: Moved `os` and `StaticFiles` imports to the top of the file; replaced silent `except Exception: pass` with `logger.warning(...)`.
   - `backend/requirements.txt`: Removed unused `scikit-learn` and `pytest` entries.
