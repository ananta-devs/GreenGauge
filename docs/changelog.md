# Changelog

All notable changes to GreenGauge are documented in this file.

## [0.1.2] - Second-Stage Adversarial Review & Core Fixes (2026-11-29)

### Fixed
- **Child-Process Lifespan Baseline Subtraction:** Fixed `TaskMembershipManager` which previously subtracted discovery-time CPU times from newly spawned child processes, causing child processes that terminated quickly to register 0.0s CPU time. Added `session_start_time` tracking; children spawned during the session now have `baseline_cpu = 0.0`, ensuring 100% of their compute work is captured.
- **CodeCarbon Fallback Component Recovery:** Fixed `CodeCarbonAdapter.stop()` which previously only checked `_total_energy` on CSV flush delays, leaving `cpu_energy`, `ram_energy`, and `gpu_energy` at 0.0. Added extraction of `_total_cpu_energy`, `_total_ram_energy`, and `_total_gpu_energy`.
- **Decoupled Host CPU Fallback:** Fixed `TaskAttributionEngine` where the fallback to estimate host CPU seconds from duration and logical cores was mistakenly nested inside `total_task_cpu_sec == 0.0`. Host CPU fallback now executes independently whenever host active CPU delta is zero or sparse.
- **Process Event Infrastructure:** Implemented `backend/src/greengauge/processes/process_events.py` with `ProcessEventListener` probing Windows ETW kernel trace accessibility and providing graceful fallback to psutil polling.
- **Hardware Smoke Test Suite:** Implemented `backend/tests/hardware/test_hardware_smoke.py` validating hardware profile detection, CodeCarbon lifecycle, eco2AI lifecycle, and process sampler attribution on the physical workstation.
- **Expanded Test Coverage:** Added 11 new tests (reaching 40 total tests across unit, integration, and hardware suites, 100% passing) covering child process inclusion, post-session-start baselines, ETW listener probes, CSV parsing/normalization, and CodeCarbon property fallbacks.

## [0.1.1] - Code Review & Measurement Rigor Hardening (2026-11-29)

### Fixed
- **Process Lifetime CPU vs Task CPU Attribution:** Added `baseline_cpu_user_sec` and `baseline_cpu_sys_sec` to `MemberProcessRecord`. Ensured that pre-existing CPU time from attached long-running processes (e.g. IDE, terminal) is deducted so only CPU time consumed during the active GreenGauge session is attributed.
- **Dynamic Root Process Addition:** Fixed `ProcessSampler` to prevent artificial CPU delta spikes when a root process is dynamically attached mid-session via `add_root(pid)`.
- **CPU Allocator Epistemic Inconsistency:** Fixed `CPUAllocator.allocate` to set `is_included_in_task_total = False` and `epistemic_class = EpistemicClass.UNSUPPORTED` when host CPU energy is zero or unavailable, ensuring consistency with RAM and GPU allocators.
- **Completeness Status Schema:** Added `CompletenessStatus.UNAVAILABLE` when no component energy can be allocated.
- **CodeCarbon Modern API:** Updated `CodeCarbonAdapter` to use `output_methods=[OutputMethod.CSV]`, eliminating deprecation warnings.
- **eco2AI File Collision Resilience:** Ensured stale/empty CSV files are purged prior to tracker startup to prevent `pandas.errors.EmptyDataError`.
- **Editable Package Installation:** Installed `greengauge` package into virtual environment, allowing standalone script execution without `ModuleNotFoundError`.
- **Expanded Test Suite:** Added 6 new unit tests covering baseline CPU subtraction, synchronous process sampling, dynamic root addition, remove root, unsupported CPU energy, and unavailable completeness status (increasing test count from 23 to 29 tests, 100% passing).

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
