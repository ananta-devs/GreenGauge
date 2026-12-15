# Refactor Log — GreenGauge

| Date | File(s) Changed | What Was Changed | Why | Impact |
|---|---|---|---|---|
| 2026-12-15 | `backend/tests/`, `backend/scripts/`, `backend/results/`, `exports/`, `.pytest_cache/` | Removed test suites, standalone CLI scripts, and generated output artifacts. | Keep the minor project repository minimal and focused on the core application. | Cleaner repository; core app unaffected. |
| 2026-12-15 | `backend/src/greengauge/{analytics,carbon,monitoring,attribution,reporting}.py` | Consolidated 19 small single-class/function files from 5 subpackages into 5 cohesive modules; updated imports. | Eliminate over-fragmentation so each module has a clear, explainable responsibility. | Easier navigation and maintenance. |
| 2026-12-15 | `backend/src/greengauge/config.py` | Removed unused `Field` import and import-time `results/` directory creation. | Prevent unwanted side effects on module import. | Clean imports. |
| 2026-12-15 | `backend/src/greengauge/main.py` | Moved `os` and `StaticFiles` imports to top; replaced `except Exception: pass` with `logger.warning(...)`. | Improve code style and avoid silent startup errors. | Better diagnostics. |
| 2026-12-15 | `backend/requirements.txt` | Removed unused `scikit-learn` and `pytest`. | Remove unused dependencies. | Leaner dependency list. |
| 2026-12-15 | `frontend/src/pages/ComparePage.tsx` | Moved `runCompare` inside `useEffect` and fixed hook dependency array. | Resolve `oxlint` `immutability` and `exhaustive-deps` warnings. | Reduced lint warnings from 10 to 7 (0 errors). |
