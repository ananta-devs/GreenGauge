# Changelog

## [0.2.1] - 2026-12-15
### Changed
- Consolidated fragmented backend subpackages (`analytics`, `carbon`, `monitoring`, `attribution`, `reporting`) into single-file modules.
- Replaced silent exception swallowing in `main.py` lifespan with structured logging.
- Removed import-time directory creation from `config.py`.

### Removed
- Removed `backend/tests/`, `backend/scripts/`, `backend/results/`, `exports/`, and pytest caches.
- Removed unused `scikit-learn` and `pytest` from `backend/requirements.txt`.
