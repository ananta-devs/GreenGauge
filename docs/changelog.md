# Changelog

All notable changes to GreenGauge are documented in this file.

## [0.1.0] - Phase 0 & Phase 1 Implementation (2026-11-29)

### Added
- Created complete documentation suite in `/docs` (Architecture, ADRs, Methodology, Synopsis Mapping).
- Designed and verified reproducible Python 3.11 virtual environment with `uv`.
- Resolved dependency conflicts: pinned `pandas==2.1.4` and `setuptools==69.5.1` for eco2AI compatibility alongside CodeCarbon 3.3.3.
- Implemented `HardwareDetector` identifying CPU, RAM, GPU, and Windows EMI / RAPL interfaces.
- Implemented `CodeCarbonAdapter` supporting machine and process tracking modes.
- Implemented `Eco2AIAdapter` supporting TDP utilization modeling and regional emission coefficients.
- Implemented `ProcessDiscovery`, `ProcessTreeManager`, and `ProcessSampler` supporting `(PID, create_time)` uniqueness, dynamic descendant tracking, and exited process preservation.
- Implemented `TaskAttributionEngine` providing mathematical CPU and RAM proportional energy allocation.
- Implemented `CarbonIntensityService` supporting regional grid emission factors with source provenance.
- Implemented controlled experimental workloads (CPU matrix multiplication, data processing, multi-process trees, ML model training).
- Developed comprehensive unit and integration test suite with 100% pass rate.
- Authored Phase 1 Measurement Validation Report.
